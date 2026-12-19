import asyncio
import logging

from datetime import datetime, timezone

from sqlalchemy import select, func

from app.core.config import settings
from app.core.shipment_rules import TERMINAL_STATUSES

from app.db.session import AsyncSessionLocal
from app.models.shipment import Shipment


logger = logging.getLogger("uvicorn.error")


async def check_overdue_shipments() -> int:

    async with AsyncSessionLocal() as db:

        statement = (
            select(func.count(Shipment.id))
            .where(
                Shipment.estimated_delivery_at
                < datetime.now(timezone.utc),

                Shipment.status.not_in(TERMINAL_STATUSES)
            )
        )

        result = await db.execute(statement)

        total = result.scalar_one()

        logger.info(
            "Overdue shipment check completed: %s overdue",
            total
        )

        return total


async def run_overdue_scheduler() -> None:

    while True:

        try:

            await check_overdue_shipments()

        except Exception:

            logger.exception(
                "Overdue shipment check failed"
            )

        await asyncio.sleep(
            max(1, settings.OVERDUE_CHECK_INTERVAL_SECONDS)
        )