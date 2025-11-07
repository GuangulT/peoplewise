from __future__ import annotations

import time
from typing import List, Optional, Tuple

from sqlalchemy import select, update, func
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.notification import (
    NotificationSubscription,
    NotificationEvent,
    NotificationDeliveryAttempt,
)
from src.schemas.notification import (
    NotificationSubscriptionCreate,
    NotificationSubscriptionUpdate,
    NotificationEventCreate,
)


class NotificationService:
    # ---------- Subscriptions ----------
    async def create_subscription(
        self, db: AsyncSession, data: NotificationSubscriptionCreate
    ) -> NotificationSubscription:
        sub = NotificationSubscription(**data.model_dump())
        db.add(sub)
        await db.commit()
        await db.refresh(sub)
        return sub

    async def list_subscriptions(
        self, db: AsyncSession, event_type: Optional[str] = None, is_active: Optional[bool] = None
    ) -> List[NotificationSubscription]:
        stmt = select(NotificationSubscription).order_by(NotificationSubscription.created_at.desc())
        if event_type:
            stmt = stmt.where(NotificationSubscription.event_type == event_type)
        if is_active is not None:
            stmt = stmt.where(NotificationSubscription.is_active == is_active)
        res = await db.execute(stmt)
        return [row[0] for row in res.all()]

    async def update_subscription(
        self, db: AsyncSession, subscription_id: int, data: NotificationSubscriptionUpdate
    ) -> Optional[NotificationSubscription]:
        stmt = (
            update(NotificationSubscription)
            .where(NotificationSubscription.subscription_id == subscription_id)
            .values(**data.model_dump(exclude_unset=True))
            .returning(NotificationSubscription)
        )
        res = await db.execute(stmt)
        row = res.first()
        if not row:
            await db.rollback()
            return None
        await db.commit()
        return row[0]

    async def delete_subscription(self, db: AsyncSession, subscription_id: int) -> bool:
        sub = await db.get(NotificationSubscription, subscription_id)
        if not sub:
            return False
        await db.delete(sub)
        await db.commit()
        return True

    # ---------- Events ----------
    async def emit_event(self, db: AsyncSession, data: NotificationEventCreate) -> NotificationEvent:
        evt = NotificationEvent(**data.model_dump())
        db.add(evt)
        await db.commit()
        await db.refresh(evt)
        return evt

    async def list_events(
        self, db: AsyncSession, event_type: Optional[str] = None, limit: int = 50, offset: int = 0
    ) -> Tuple[List[NotificationEvent], int]:
        base = select(NotificationEvent)
        if event_type:
            base = base.where(NotificationEvent.event_type == event_type)

        count_stmt = select(func.count()).select_from(base.subquery())
        total = (await db.execute(count_stmt)).scalar_one()

        stmt = base.order_by(NotificationEvent.created_at.desc()).limit(limit).offset(offset)
        res = await db.execute(stmt)
        return [r[0] for r in res.all()], total

    async def list_deliveries(
        self, db: AsyncSession, event_id: Optional[int] = None, subscription_id: Optional[int] = None
    ) -> List[NotificationDeliveryAttempt]:
        stmt = select(NotificationDeliveryAttempt).order_by(NotificationDeliveryAttempt.created_at.desc())
        if event_id:
            stmt = stmt.where(NotificationDeliveryAttempt.event_id == event_id)
        if subscription_id:
            stmt = stmt.where(NotificationDeliveryAttempt.subscription_id == subscription_id)
        res = await db.execute(stmt)
        return [r[0] for r in res.all()]

    # ---------- Fan-out (stub for now) ----------
    async def process_event_best_effort(self, db: AsyncSession, event: NotificationEvent) -> int:
        """
        Best-effort, synchronous fan-out to active subscriptions for the event type.
        For production, move to a background worker with retries & backoff.
        """
        stmt = select(NotificationSubscription).where(
            NotificationSubscription.is_active.is_(True),
            NotificationSubscription.event_type == event.event_type,
        )
        subs = [r[0] for r in (await db.execute(stmt)).all()]
        attempts = 0

        for sub in subs:
            started = time.perf_counter()
            # Here you would actually send webhook/email.
            # For now we simulate "success".
            attempt = NotificationDeliveryAttempt(
                event_id=event.event_id,
                subscription_id=sub.subscription_id,
                attempt_no=1,
                channel=sub.channel,
                status="success",
                http_status_code=200 if sub.channel == "webhook" else None,
                provider_message_id="simulated" if sub.channel == "email" else None,
                error_message=None,
                duration_ms=int((time.perf_counter() - started) * 1000),
            )
            db.add(attempt)
            attempts += 1

            # touch subscription last_delivered_at
            sub.last_delivered_at = event.created_at

        # Mark event as processed
        event.processed_at = event.created_at
        await db.commit()
        return attempts


def get_notification_service() -> NotificationService:
    return NotificationService()
