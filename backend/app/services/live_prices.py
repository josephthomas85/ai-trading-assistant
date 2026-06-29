from datetime import UTC, datetime

from redis.asyncio import Redis

from app.repositories.market_data import LivePriceRepository
from app.schemas.requests import LivePriceIngestRequest


class LivePriceService:
    def __init__(self, repository: LivePriceRepository, redis_client: Redis | None = None) -> None:
        self.repository = repository
        self.redis = redis_client

    async def upsert(self, payload: LivePriceIngestRequest) -> dict:
        stored = await self.repository.upsert(payload)
        data = {
            "symbol": stored.symbol,
            "price": float(stored.price),
            "ts": stored.ts.isoformat(),
            "change_pct": float(stored.change_pct) if stored.change_pct is not None else None,
            "source": stored.source,
        }
        if self.redis is not None:
            await self.redis.hset(f"live_price:{stored.symbol}", mapping={k: "" if v is None else str(v) for k, v in data.items()})
            await self.redis.expire(f"live_price:{stored.symbol}", 900)
        return data

    async def get(self, symbol: str) -> dict | None:
        normalized = symbol.upper()
        if self.redis is not None:
            cached = await self.redis.hgetall(f"live_price:{normalized}")
            if cached:
                return {
                    "symbol": cached.get("symbol", normalized),
                    "price": float(cached["price"]),
                    "ts": cached.get("ts", datetime.now(UTC).isoformat()),
                    "change_pct": float(cached["change_pct"]) if cached.get("change_pct") else None,
                    "source": cached.get("source", "redis"),
                    "cache": "hit",
                }
        stored = await self.repository.get(normalized)
        if stored is None:
            return None
        return {
            "symbol": stored.symbol,
            "price": float(stored.price),
            "ts": stored.ts.isoformat(),
            "change_pct": float(stored.change_pct) if stored.change_pct is not None else None,
            "source": stored.source,
            "cache": "miss",
        }
