from app.repositories.market_data import CandleRepository, MarketSnapshotRepository
from app.schemas.requests import CandleIngestRequest, MarketSnapshotIngestRequest


class MarketIngestionService:
    def __init__(
        self,
        candle_repository: CandleRepository,
        snapshot_repository: MarketSnapshotRepository,
    ) -> None:
        self.candle_repository = candle_repository
        self.snapshot_repository = snapshot_repository

    async def ingest_candles(self, payload: CandleIngestRequest) -> dict[str, int]:
        count = await self.candle_repository.upsert_many(payload.candles)
        return {"ingested": count}

    async def ingest_snapshot(self, payload: MarketSnapshotIngestRequest) -> dict[str, str]:
        snapshot = await self.snapshot_repository.upsert(payload)
        return {"region": snapshot.region, "ts": snapshot.ts.isoformat(), "status": "stored"}
