from datetime import UTC, datetime

from sqlalchemy import select
from sqlalchemy.dialects.postgresql import insert
from sqlalchemy.ext.asyncio import AsyncSession

from app.models.market_data import Candle, LivePrice, MarketSnapshot, ScannerResultRecord, TechnicalIndicator
from app.models.trading import IndicatorSnapshot, ScannerResult
from app.schemas.requests import CandleIngestItem, LivePriceIngestRequest, MarketSnapshotIngestRequest


class CandleRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def upsert_many(self, candles: list[CandleIngestItem]) -> int:
        rows = [
            {
                "ts": candle.ts,
                "symbol": candle.symbol.upper(),
                "timeframe": candle.timeframe,
                "open": candle.open,
                "high": candle.high,
                "low": candle.low,
                "close": candle.close,
                "volume": candle.volume,
                "vwap": candle.vwap,
            }
            for candle in candles
        ]
        statement = insert(Candle).values(rows)
        update_columns = {
            "open": statement.excluded.open,
            "high": statement.excluded.high,
            "low": statement.excluded.low,
            "close": statement.excluded.close,
            "volume": statement.excluded.volume,
            "vwap": statement.excluded.vwap,
        }
        await self.session.execute(
            statement.on_conflict_do_update(
                index_elements=["ts", "symbol", "timeframe"],
                set_=update_columns,
            )
        )
        await self.session.commit()
        return len(rows)

    async def recent(self, symbol: str, timeframe: str, limit: int = 200) -> list[Candle]:
        result = await self.session.execute(
            select(Candle)
            .where(Candle.symbol == symbol.upper(), Candle.timeframe == timeframe)
            .order_by(Candle.ts.desc())
            .limit(limit)
        )
        return list(reversed(result.scalars().all()))

    async def symbols_with_recent_candles(self, timeframe: str, limit: int = 50) -> list[str]:
        result = await self.session.execute(
            select(Candle.symbol)
            .where(Candle.timeframe == timeframe)
            .group_by(Candle.symbol)
            .order_by(Candle.symbol)
            .limit(limit)
        )
        return list(result.scalars().all())


class TechnicalIndicatorRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def upsert_snapshot(self, snapshot: IndicatorSnapshot) -> int:
        statement = insert(TechnicalIndicator).values(
            ts=datetime.now(UTC),
            symbol=snapshot.symbol,
            timeframe=snapshot.timeframe,
            values=snapshot.model_dump(),
        )
        await self.session.execute(
            statement.on_conflict_do_update(
                index_elements=["ts", "symbol", "timeframe"],
                set_={"values": statement.excluded.values},
            )
        )
        await self.session.commit()
        return 1


class ScannerResultRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def store_many(self, results: list[ScannerResult], strategy: str = "indicator_score") -> int:
        if not results:
            return 0
        now = datetime.now(UTC)
        rows = [
            {
                "ts": now,
                "symbol": result.symbol,
                "strategy": strategy,
                "action": result.action.value,
                "success_probability": result.success_probability,
                "risk_score": result.risk_score,
                "features": {"setup": result.setup, "expected_move_pct": result.expected_move_pct, **result.indicators},
            }
            for result in results
        ]
        statement = insert(ScannerResultRecord).values(rows)
        await self.session.execute(
            statement.on_conflict_do_update(
                index_elements=["ts", "symbol", "strategy"],
                set_={
                    "action": statement.excluded.action,
                    "success_probability": statement.excluded.success_probability,
                    "risk_score": statement.excluded.risk_score,
                    "features": statement.excluded.features,
                },
            )
        )
        await self.session.commit()
        return len(rows)


class LivePriceRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def upsert(self, payload: LivePriceIngestRequest) -> LivePrice:
        statement = insert(LivePrice).values(
            symbol=payload.symbol.upper(),
            ts=payload.ts,
            price=payload.price,
            change_pct=payload.change_pct,
            source=payload.source,
        )
        await self.session.execute(
            statement.on_conflict_do_update(
                index_elements=["symbol"],
                set_={
                    "ts": statement.excluded.ts,
                    "price": statement.excluded.price,
                    "change_pct": statement.excluded.change_pct,
                    "source": statement.excluded.source,
                },
            )
        )
        await self.session.commit()
        result = await self.session.execute(select(LivePrice).where(LivePrice.symbol == payload.symbol.upper()))
        return result.scalar_one()

    async def get(self, symbol: str) -> LivePrice | None:
        result = await self.session.execute(select(LivePrice).where(LivePrice.symbol == symbol.upper()))
        return result.scalar_one_or_none()


class MarketSnapshotRepository:
    def __init__(self, session: AsyncSession) -> None:
        self.session = session

    async def upsert(self, payload: MarketSnapshotIngestRequest) -> MarketSnapshot:
        statement = insert(MarketSnapshot).values(
            ts=payload.ts,
            region=payload.region.upper(),
            regime=payload.regime,
            indices=payload.indices,
            breadth=payload.breadth,
            macro=payload.macro,
        )
        await self.session.execute(
            statement.on_conflict_do_update(
                index_elements=["ts", "region"],
                set_={
                    "regime": statement.excluded.regime,
                    "indices": statement.excluded.indices,
                    "breadth": statement.excluded.breadth,
                    "macro": statement.excluded.macro,
                },
            )
        )
        await self.session.commit()
        result = await self.session.execute(
            select(MarketSnapshot).where(
                MarketSnapshot.ts == payload.ts,
                MarketSnapshot.region == payload.region.upper(),
            )
        )
        return result.scalar_one()

    async def latest(self, region: str) -> MarketSnapshot | None:
        result = await self.session.execute(
            select(MarketSnapshot)
            .where(MarketSnapshot.region == region.upper())
            .order_by(MarketSnapshot.ts.desc())
            .limit(1)
        )
        return result.scalar_one_or_none()
