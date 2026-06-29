from uuid import UUID

from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.app_data import BacktestRun, Trade, User, Watchlist
from app.models.trading import BacktestResult
from app.schemas.requests import BacktestRequest, RegisterUserRequest, TradeCreateRequest, WatchlistCreateRequest


class UserRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def get_by_email(self, email: str) -> User | None:
        result = await self.session.execute(select(User).where(User.email == email.lower()))
        return result.scalar_one_or_none()

    async def create(self, payload: RegisterUserRequest, password_hash: str) -> User:
        user = User(
            email=payload.email.lower(),
            display_name=payload.display_name,
            password_hash=password_hash,
        )
        self.session.add(user)
        await self.session.commit()
        await self.session.refresh(user)
        return user


class WatchlistRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, payload: WatchlistCreateRequest) -> Watchlist:
        watchlist = Watchlist(
            user_id=payload.user_id,
            name=payload.name,
            symbols=[symbol.upper() for symbol in payload.symbols],
        )
        self.session.add(watchlist)
        await self.session.commit()
        await self.session.refresh(watchlist)
        return watchlist

    async def list_for_user(self, user_id: UUID) -> list[Watchlist]:
        result = await self.session.execute(
            select(Watchlist).where(Watchlist.user_id == user_id).order_by(Watchlist.created_at)
        )
        return list(result.scalars().all())


class TradeRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, payload: TradeCreateRequest) -> Trade:
        trade = Trade(
            user_id=payload.user_id,
            portfolio_id=payload.portfolio_id,
            symbol=payload.symbol.upper(),
            side=payload.side,
            status="active" if payload.entry_price else "planned",
            entry_price=payload.entry_price,
            stop_loss=payload.stop_loss,
            target=payload.target,
            quantity=payload.quantity,
            ai_confidence=payload.ai_confidence,
            reasoning=payload.reasoning,
        )
        self.session.add(trade)
        await self.session.commit()
        await self.session.refresh(trade)
        return trade

    async def list_active_for_user(self, user_id: UUID) -> list[Trade]:
        result = await self.session.execute(
            select(Trade)
            .where(Trade.user_id == user_id, Trade.status.in_(("planned", "active")))
            .order_by(Trade.created_at.desc())
        )
        return list(result.scalars().all())


class BacktestRunRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def create(self, payload: BacktestRequest, result: BacktestResult) -> BacktestRun:
        backtest_run = BacktestRun(
            user_id=payload.user_id,
            symbol=result.symbol,
            strategy=result.strategy,
            timeframe=payload.timeframe,
            parameters={
                "initial_capital": payload.initial_capital,
                "risk_per_trade_pct": payload.risk_per_trade_pct,
                "slippage_pct": payload.slippage_pct,
                "costs_pct": payload.costs_pct,
                "limit": payload.limit,
            },
            metrics={
                "win_rate": result.win_rate,
                "profit_factor": result.profit_factor,
                "max_drawdown": result.max_drawdown,
                "expectancy": result.expectancy,
                "total_pnl": result.total_pnl,
            },
            trades=[trade.model_dump() for trade in result.trades],
        )
        self.session.add(backtest_run)
        await self.session.commit()
        await self.session.refresh(backtest_run)
        return backtest_run

    async def list_recent(self, user_id: UUID | None = None, limit: int = 20) -> list[BacktestRun]:
        statement = select(BacktestRun).order_by(BacktestRun.created_at.desc()).limit(limit)
        if user_id is not None:
            statement = (
                select(BacktestRun)
                .where(BacktestRun.user_id == user_id)
                .order_by(BacktestRun.created_at.desc())
                .limit(limit)
            )
        result = await self.session.execute(statement)
        return list(result.scalars().all())
