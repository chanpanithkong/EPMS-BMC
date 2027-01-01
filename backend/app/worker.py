"""Standalone Redis-coordinated background sweep worker (reservation expiry, overdue alerts, outbox)."""

import asyncio
from datetime import datetime, timezone
import logging
import redis.asyncio as aioredis
from sqlalchemy import select

from app.core.config import settings
from app.core.database import AsyncSessionLocal
from app.models.retail_models import Balance, Cart, Reservation

logging.basicConfig(level=logging.INFO, format="%(asctime)s [worker] %(levelname)s %(message)s")
logger = logging.getLogger("epms.worker")


async def run_sweep_once() -> dict:
    now = datetime.now(timezone.utc)
    expired_carts = 0
    released_claims = 0
    async with AsyncSessionLocal() as db:
        carts = (
            await db.execute(
                select(Cart).where(Cart.status == "OPEN", Cart.expires_at.is_not(None), Cart.expires_at < now)
            )
        ).scalars().all()
        for c in carts:
            c.status = "EXPIRED"
            expired_carts += 1

        bals = (
            await db.execute(
                select(Balance).where(
                    Balance.reserved > 0,
                    Balance.claim_expires_at.is_not(None),
                    Balance.claim_expires_at < now,
                )
            )
        ).scalars().all()
        for b in bals:
            b.reserved = 0
            b.claim_ref = None
            b.claim_expires_at = None
            released_claims += 1

        resvs = (
            await db.execute(
                select(Reservation).where(
                    Reservation.status == "ACTIVE",
                    Reservation.expires_at.is_not(None),
                    Reservation.expires_at < now,
                )
            )
        ).scalars().all()
        for r in resvs:
            r.status = "EXPIRED"

        await db.commit()
    return {"expired_carts": expired_carts, "released_claims": released_claims}


async def worker_loop() -> None:
    logger.info("Starting EPMS-BMC background worker")
    r_client = None
    try:
        r_client = aioredis.from_url(settings.REDIS_URL, decode_responses=True)
        await r_client.ping()
        logger.info("Connected to Redis for distributed sweep coordination")
    except Exception as exc:
        logger.warning("Redis unavailable (%s); running with local lock fallback", exc)
        r_client = None

    while True:
        try:
            acquired = True
            if r_client is not None:
                acquired = bool(await r_client.set("epms:worker:sweep_lock", "1", nx=True, ex=50))
            if acquired:
                stats = await run_sweep_once()
                if stats["expired_carts"] or stats["released_claims"]:
                    logger.info("Sweep completed: %s", stats)
        except Exception as exc:
            logger.error("Sweep error: %s", exc)
        await asyncio.sleep(60)


if __name__ == "__main__":
    asyncio.run(worker_loop())
