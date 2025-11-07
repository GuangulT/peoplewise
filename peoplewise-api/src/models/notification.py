from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum as PyEnum
from typing import Optional

from sqlalchemy import String, Integer, Text, JSON, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship
from sqlalchemy.dialects.postgresql import JSONB

from src.db.base import Base, TimestampMixin


class NotificationChannelEnum(str, PyEnum):
    webhook = "webhook"
    email = "email"


class NotificationSubscription(Base, TimestampMixin):
    __tablename__ = "notification_subscription"

    subscription_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    # scope
    user_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)  # null => org/system wide

    # routing
    event_type: Mapped[str] = mapped_column(String(120))       # e.g. "leave.request.created"
    channel: Mapped[str] = mapped_column(String(30))           # "webhook" | "email"

    # webhook fields
    webhook_url: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    webhook_secret: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # email fields
    email_address: Mapped[Optional[str]] = mapped_column(String(320), nullable=True)

    # state
    is_active: Mapped[bool] = mapped_column(default=True)
    last_delivered_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)

    deliveries: Mapped[list["NotificationDeliveryAttempt"]] = relationship(
        back_populates="subscription", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_notification_subscription_active", "is_active"),
        Index("ix_notification_subscription_event", "event_type"),
    )


class NotificationEvent(Base, TimestampMixin):
    __tablename__ = "notification_event"

    event_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    event_type: Mapped[str] = mapped_column(String(120), nullable=False)
    actor_user_id: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    entity_type: Mapped[str] = mapped_column(String(80), nullable=False)  # "leave_request", "hr_case", ...
    entity_id: Mapped[str] = mapped_column(String(80), nullable=False)

    payload_json: Mapped[dict] = mapped_column(JSONB, nullable=False, default=dict)
    processed_at: Mapped[Optional[datetime]] = mapped_column(nullable=True)

    deliveries: Mapped[list["NotificationDeliveryAttempt"]] = relationship(
        back_populates="event", cascade="all, delete-orphan"
    )

    __table_args__ = (
        Index("ix_notification_event_type_created", "event_type", "created_at"),
    )


class NotificationDeliveryAttempt(Base, TimestampMixin):
    __tablename__ = "notification_delivery_attempt"

    attempt_id: Mapped[int] = mapped_column(primary_key=True, autoincrement=True)

    event_id: Mapped[int] = mapped_column(ForeignKey("notification_event.event_id", ondelete="CASCADE"), nullable=False)
    subscription_id: Mapped[int] = mapped_column(
        ForeignKey("notification_subscription.subscription_id", ondelete="CASCADE"),
        nullable=False
    )

    attempt_no: Mapped[int] = mapped_column(Integer, default=1)
    channel: Mapped[str] = mapped_column(String(30))

    status: Mapped[str] = mapped_column(String(20))  # "success" | "failure"
    http_status_code: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    provider_message_id: Mapped[Optional[str]] = mapped_column(String(120), nullable=True)
    error_message: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    duration_ms: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)

    event: Mapped[NotificationEvent] = relationship(back_populates="deliveries")
    subscription: Mapped[NotificationSubscription] = relationship(back_populates="deliveries")

    __table_args__ = (
        Index("ix_notification_delivery_event", "event_id"),
        Index("ix_notification_delivery_sub", "subscription_id"),
        Index("ix_notification_delivery_status", "status"),
    )
