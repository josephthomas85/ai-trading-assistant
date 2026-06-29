from uuid import UUID

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import Settings, get_settings
from app.db.postgres import get_postgres_session
from app.db.redis import get_redis_client
from app.db.timescale import get_timescale_session
from app.repositories.app_data import BacktestRunRepository, TradeRepository, UserRepository, WatchlistRepository
from app.repositories.market_data import (
    CandleRepository,
    LivePriceRepository,
    MarketSnapshotRepository,
    ScannerResultRepository,
    TechnicalIndicatorRepository,
)
from app.schemas.requests import (
    BacktestRequest,
    CandleIngestRequest,
    LivePriceIngestRequest,
    LoginRequest,
    MarketSnapshotIngestRequest,
    RecommendationRequest,
    RegisterUserRequest,
    ScannerRequest,
    StrategyEvaluateRequest,
    TradeCreateRequest,
    WatchlistCreateRequest,
)
from app.services.auth import AuthService
from app.services.backtesting import BacktestingService
from app.services.live_prices import LivePriceService
from app.services.market_ingestion import MarketIngestionService
from app.services.market_data import MarketDataService
from app.services.prediction import PredictionService
from app.services.scanner import ScannerService
from app.services.scanner import demo_candles
from app.services.strategies import StrategyEngine
from app.services.technical_indicators import CandlePoint, TechnicalIndicatorService
from app.services.trade_monitor import TradeMonitorService

router = APIRouter()


def candle_points_from_records(records, symbol: str, timeframe: str) -> list[CandlePoint]:
    return [
        CandlePoint(
            symbol=candle.symbol,
            timeframe=candle.timeframe,
            open=float(candle.open),
            high=float(candle.high),
            low=float(candle.low),
            close=float(candle.close),
            volume=float(candle.volume),
            vwap=float(candle.vwap) if candle.vwap is not None else None,
        )
        for candle in records
    ] or demo_candles(symbol=symbol, timeframe=timeframe)


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/auth/register", status_code=status.HTTP_201_CREATED)
async def register_user(
    payload: RegisterUserRequest,
    session: AsyncSession = Depends(get_postgres_session),
    settings: Settings = Depends(get_settings),
) -> dict:
    users = UserRepository(session)
    existing_user = await users.get_by_email(payload.email)
    if existing_user:
        raise HTTPException(status_code=status.HTTP_409_CONFLICT, detail="Email is already registered")

    auth = AuthService(settings)
    user = await users.create(payload, password_hash=auth.hash_password(payload.password))
    return {
        "user": {
            "id": user.id,
            "email": user.email,
            "display_name": user.display_name,
            "status": user.status,
        },
        "access_token": auth.issue_access_token(user),
        "token_type": "bearer",
    }


@router.post("/auth/login")
async def login_user(
    payload: LoginRequest,
    session: AsyncSession = Depends(get_postgres_session),
    settings: Settings = Depends(get_settings),
) -> dict:
    user = await UserRepository(session).get_by_email(payload.email)
    auth = AuthService(settings)
    if not user or not auth.verify_password(payload.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid email or password",
        )
    return {
        "user": {
            "id": user.id,
            "email": user.email,
            "display_name": user.display_name,
            "status": user.status,
        },
        "access_token": auth.issue_access_token(user),
        "token_type": "bearer",
    }


@router.get("/market/snapshot")
def market_snapshot() -> dict:
    return MarketDataService().get_snapshot()


@router.post("/market/snapshot", status_code=status.HTTP_201_CREATED)
async def ingest_market_snapshot(
    payload: MarketSnapshotIngestRequest,
    session: AsyncSession = Depends(get_timescale_session),
) -> dict:
    service = MarketIngestionService(
        candle_repository=CandleRepository(session),
        snapshot_repository=MarketSnapshotRepository(session),
    )
    return await service.ingest_snapshot(payload)


@router.post("/market/candles", status_code=status.HTTP_201_CREATED)
async def ingest_candles(
    payload: CandleIngestRequest,
    session: AsyncSession = Depends(get_timescale_session),
) -> dict:
    service = MarketIngestionService(
        candle_repository=CandleRepository(session),
        snapshot_repository=MarketSnapshotRepository(session),
    )
    return await service.ingest_candles(payload)


@router.get("/market/candles/{symbol}")
async def recent_candles(
    symbol: str,
    timeframe: str = Query(default="1m", min_length=1, max_length=12),
    limit: int = Query(default=200, ge=1, le=1000),
    session: AsyncSession = Depends(get_timescale_session),
) -> dict:
    candles = await CandleRepository(session).recent(symbol=symbol, timeframe=timeframe, limit=limit)
    return {"symbol": symbol.upper(), "timeframe": timeframe, "candles": candles}


@router.get("/scanner")
async def scanner(
    symbols: list[str] = Query(default=["RELIANCE", "HDFCBANK", "INFY"]),
    timeframe: str = Query(default="1m", min_length=1, max_length=12),
    session: AsyncSession = Depends(get_timescale_session),
) -> dict:
    service = ScannerService(
        candle_repository=CandleRepository(session),
        indicator_repository=TechnicalIndicatorRepository(session),
        scanner_repository=ScannerResultRepository(session),
    )
    return {"results": await service.scan(symbols=symbols, timeframe=timeframe)}


@router.post("/scanner")
async def run_scanner(
    payload: ScannerRequest,
    session: AsyncSession = Depends(get_timescale_session),
) -> dict:
    service = ScannerService(
        candle_repository=CandleRepository(session),
        indicator_repository=TechnicalIndicatorRepository(session),
        scanner_repository=ScannerResultRepository(session),
    )
    return {"results": await service.scan(symbols=payload.symbols, timeframe=payload.timeframe, limit=payload.limit)}


@router.get("/indicators/{symbol}")
async def indicator_snapshot(
    symbol: str,
    timeframe: str = Query(default="1m", min_length=1, max_length=12),
    session: AsyncSession = Depends(get_timescale_session),
) -> dict:
    stored_candles = await CandleRepository(session).recent(symbol=symbol, timeframe=timeframe, limit=120)
    candles = candle_points_from_records(stored_candles, symbol, timeframe)
    snapshot = TechnicalIndicatorService().snapshot(symbol, timeframe, candles)
    await TechnicalIndicatorRepository(session).upsert_snapshot(snapshot)
    return {"indicators": snapshot}


@router.post("/market/live-prices", status_code=status.HTTP_201_CREATED)
async def ingest_live_price(
    payload: LivePriceIngestRequest,
    session: AsyncSession = Depends(get_timescale_session),
) -> dict:
    service = LivePriceService(
        repository=LivePriceRepository(session),
        redis_client=get_redis_client(),
    )
    return {"live_price": await service.upsert(payload)}


@router.get("/market/live-prices/{symbol}")
async def get_live_price(
    symbol: str,
    session: AsyncSession = Depends(get_timescale_session),
) -> dict:
    service = LivePriceService(
        repository=LivePriceRepository(session),
        redis_client=get_redis_client(),
    )
    live_price = await service.get(symbol)
    if live_price is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Live price not found")
    return {"live_price": live_price}


@router.post("/recommendation")
def recommendation(payload: RecommendationRequest, settings: Settings = Depends(get_settings)) -> dict:
    recommendation_result = PredictionService(settings).recommend(
        symbol=payload.symbol,
        entry_price=payload.entry_price,
    )
    return {"recommendation": recommendation_result}


@router.get("/strategies")
def list_strategies() -> dict:
    return {"strategies": StrategyEngine().list_strategies()}


@router.post("/strategies/evaluate")
async def evaluate_strategy(
    payload: StrategyEvaluateRequest,
    session: AsyncSession = Depends(get_timescale_session),
) -> dict:
    stored_candles = await CandleRepository(session).recent(
        symbol=payload.symbol,
        timeframe=payload.timeframe,
        limit=payload.limit,
    )
    candles = candle_points_from_records(stored_candles, payload.symbol, payload.timeframe)
    signal = StrategyEngine().evaluate(payload.strategy, payload.symbol, payload.timeframe, candles)
    return {"signal": signal}


@router.post("/backtests/run")
async def run_backtest(
    payload: BacktestRequest,
    timescale_session: AsyncSession = Depends(get_timescale_session),
    postgres_session: AsyncSession = Depends(get_postgres_session),
) -> dict:
    stored_candles = await CandleRepository(timescale_session).recent(
        symbol=payload.symbol,
        timeframe=payload.timeframe,
        limit=payload.limit,
    )
    candles = candle_points_from_records(stored_candles, payload.symbol, payload.timeframe)
    result = BacktestingService().run(
        symbol=payload.symbol,
        strategy=payload.strategy,
        timeframe=payload.timeframe,
        candles=candles,
        initial_capital=payload.initial_capital,
        risk_per_trade_pct=payload.risk_per_trade_pct,
        slippage_pct=payload.slippage_pct,
        costs_pct=payload.costs_pct,
    )
    stored_run = await BacktestRunRepository(postgres_session).create(payload, result)
    return {"backtest": result, "run_id": stored_run.id}


@router.get("/backtests")
async def list_backtests(
    user_id: UUID | None = None,
    limit: int = Query(default=20, ge=1, le=100),
    session: AsyncSession = Depends(get_postgres_session),
) -> dict:
    runs = await BacktestRunRepository(session).list_recent(user_id=user_id, limit=limit)
    return {"backtests": runs}


@router.get("/trades/active")
def active_trades() -> dict:
    return {"trades": TradeMonitorService().active_trades()}


@router.post("/trades", status_code=status.HTTP_201_CREATED)
async def create_trade(
    payload: TradeCreateRequest,
    session: AsyncSession = Depends(get_postgres_session),
) -> dict:
    trade = await TradeRepository(session).create(payload)
    return {"trade": trade}


@router.get("/users/{user_id}/trades/active")
async def active_user_trades(
    user_id: UUID,
    session: AsyncSession = Depends(get_postgres_session),
) -> dict:
    trades = await TradeRepository(session).list_active_for_user(user_id)
    return {"trades": trades}


@router.post("/watchlists", status_code=status.HTTP_201_CREATED)
async def create_watchlist(
    payload: WatchlistCreateRequest,
    session: AsyncSession = Depends(get_postgres_session),
) -> dict:
    watchlist = await WatchlistRepository(session).create(payload)
    return {"watchlist": watchlist}


@router.get("/users/{user_id}/watchlists")
async def list_watchlists(
    user_id: UUID,
    session: AsyncSession = Depends(get_postgres_session),
) -> dict:
    watchlists = await WatchlistRepository(session).list_for_user(user_id)
    return {"watchlists": watchlists}
