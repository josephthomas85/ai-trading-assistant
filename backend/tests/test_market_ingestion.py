import asyncio
from datetime import UTC, datetime

from app.schemas.requests import CandleIngestItem, CandleIngestRequest, MarketSnapshotIngestRequest
from app.services.market_ingestion import MarketIngestionService


class FakeCandleRepository:
    async def upsert_many(self, candles):
        return len(candles)


class FakeSnapshot:
    region = "IN"
    ts = datetime(2026, 6, 28, 9, 15, tzinfo=UTC)


class FakeSnapshotRepository:
    async def upsert(self, payload):
        return FakeSnapshot()


def test_ingest_candles_returns_count() -> None:
    service = MarketIngestionService(FakeCandleRepository(), FakeSnapshotRepository())
    payload = CandleIngestRequest(
        candles=[
            CandleIngestItem(
                ts=datetime(2026, 6, 28, 9, 15, tzinfo=UTC),
                symbol="RELIANCE",
                timeframe="1m",
                open=2500,
                high=2510,
                low=2498,
                close=2508,
                volume=1000,
            )
        ]
    )

    assert asyncio.run(service.ingest_candles(payload)) == {"ingested": 1}


def test_ingest_snapshot_returns_storage_status() -> None:
    service = MarketIngestionService(FakeCandleRepository(), FakeSnapshotRepository())
    payload = MarketSnapshotIngestRequest(
        ts=datetime(2026, 6, 28, 9, 15, tzinfo=UTC),
        region="IN",
        regime="mild bullish",
    )

    assert asyncio.run(service.ingest_snapshot(payload)) == {
        "region": "IN",
        "ts": "2026-06-28T09:15:00+00:00",
        "status": "stored",
    }
