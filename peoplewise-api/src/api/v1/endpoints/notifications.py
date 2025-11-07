from __future__ import annotations

from typing import List, Optional, Tuple

from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.database import get_db
from src.schemas.base import SuccessResponse
from src.schemas.notification import (
    NotificationSubscriptionCreate,
    NotificationSubscriptionUpdate,
    NotificationSubscriptionRead,
    NotificationEventCreate,
    NotificationEventRead,
    NotificationDeliveryAttemptRead,
    NotificationTestRequest,
)
from src.services.notification_service import (
    NotificationService,
    get_notification_service,
)

router = APIRouter()


# ---------- Subscriptions ----------
@router.post(
    "/subscribe",
    response_model=SuccessResponse[NotificationSubscriptionRead],
    status_code=status.HTTP_201_CREATED,
    summary="Create/subscribe notification",
)
async def create_subscription(
    body: NotificationSubscriptionCreate,
    db: AsyncSession = Depends(get_db),
    svc: NotificationService = Depends(get_notification_service),
):
    # Quick validation: channel-specific fields
    if body.channel == "webhook" and not body.webhook_url:
        raise HTTPException(status_code=422, detail="webhook_url required for webhook channel")
    if body.channel == "email" and not body.email_address:
        raise HTTPException(status_code=422, detail="email_address required for email channel")

    sub = await svc.create_subscription(db, body)
    return SuccessResponse(data=sub, message="Subscription created.")


@router.get(
    "/subscriptions",
    response_model=SuccessResponse[List[NotificationSubscriptionRead]],
    summary="List subscriptions",
)
async def list_subscriptions(
    event_type: Optional[str] = Query(None),
    is_active: Optional[bool] = Query(None),
    db: AsyncSession = Depends(get_db),
    svc: NotificationService = Depends(get_notification_service),
):
    subs = await svc.list_subscriptions(db, event_type, is_active)
    return SuccessResponse(data=subs)


@router.patch(
    "/subscriptions/{subscription_id}",
    response_model=SuccessResponse[NotificationSubscriptionRead],
    summary="Update subscription",
)
async def update_subscription(
    subscription_id: int,
    body: NotificationSubscriptionUpdate,
    db: AsyncSession = Depends(get_db),
    svc: NotificationService = Depends(get_notification_service),
):
    sub = await svc.update_subscription(db, subscription_id, body)
    if not sub:
        raise HTTPException(status_code=404, detail="Subscription not found")
    return SuccessResponse(data=sub, message="Subscription updated.")


@router.delete(
    "/subscriptions/{subscription_id}",
    response_model=SuccessResponse[None],
    summary="Delete subscription",
)
async def delete_subscription(
    subscription_id: int,
    db: AsyncSession = Depends(get_db),
    svc: NotificationService = Depends(get_notification_service),
):
    ok = await svc.delete_subscription(db, subscription_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Subscription not found")
    return SuccessResponse(message="Subscription deleted.")


# ---------- Events ----------
@router.post(
    "/test",
    response_model=SuccessResponse[NotificationEventRead],
    summary="Emit a test event and best-effort deliver",
)
async def test_notification(
    body: NotificationTestRequest,
    db: AsyncSession = Depends(get_db),
    svc: NotificationService = Depends(get_notification_service),
):
    evt = await svc.emit_event(
        db,
        NotificationEventCreate(
            event_type=body.event_type,
            actor_user_id=None,
            entity_type=body.entity_type,
            entity_id=body.entity_id,
            payload_json=body.payload_json,
        ),
    )
    await svc.process_event_best_effort(db, evt)
    return SuccessResponse(data=evt, message="Test event processed.")


@router.get(
    "/events",
    response_model=SuccessResponse[List[NotificationEventRead]],
    summary="List events (most recent first)",
)
async def list_events(
    event_type: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    limit: int = Query(50, ge=1, le=200),
    db: AsyncSession = Depends(get_db),
    svc: NotificationService = Depends(get_notification_service),
):
    offset = (page - 1) * limit
    items, total = await svc.list_events(db, event_type, limit=limit, offset=offset)
    # keep response simple; add pagination struct later if needed
    return SuccessResponse(data=items, message=f"total={total}")


@router.get(
    "/deliveries",
    response_model=SuccessResponse[List[NotificationDeliveryAttemptRead]],
    summary="List delivery attempts",
)
async def list_deliveries(
    event_id: Optional[int] = Query(None),
    subscription_id: Optional[int] = Query(None),
    db: AsyncSession = Depends(get_db),
    svc: NotificationService = Depends(get_notification_service),
):
    attempts = await svc.list_deliveries(db, event_id=event_id, subscription_id=subscription_id)
    return SuccessResponse(data=attempts)
