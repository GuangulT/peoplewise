from __future__ import annotations

from datetime import datetime
from typing import Optional, Literal

from pydantic import BaseModel, EmailStr, Field, AnyUrl

ChannelLiteral = Literal["webhook", "email"]


# ---------- Subscriptions ----------
class NotificationSubscriptionBase(BaseModel):
    user_id: Optional[int] = None
    event_type: str = Field(..., max_length=120)
    channel: ChannelLiteral

    # One of these must be present depending on channel
    webhook_url: Optional[AnyUrl] = None
    webhook_secret: Optional[str] = None
    email_address: Optional[EmailStr] = None

    is_active: bool = True


class NotificationSubscriptionCreate(NotificationSubscriptionBase):
    pass


class NotificationSubscriptionUpdate(BaseModel):
    is_active: Optional[bool] = None
    webhook_url: Optional[AnyUrl] = None
    webhook_secret: Optional[str] = None
    email_address: Optional[EmailStr] = None


class NotificationSubscriptionRead(NotificationSubscriptionBase):
    subscription_id: int
    last_delivered_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ---------- Events ----------
class NotificationEventCreate(BaseModel):
    event_type: str
    actor_user_id: Optional[int] = None
    entity_type: str
    entity_id: str
    payload_json: dict = Field(default_factory=dict)


class NotificationEventRead(NotificationEventCreate):
    event_id: int
    processed_at: Optional[datetime] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ---------- Delivery Attempts ----------
class NotificationDeliveryAttemptRead(BaseModel):
    attempt_id: int
    event_id: int
    subscription_id: int
    attempt_no: int
    channel: ChannelLiteral
    status: Literal["success", "failure"]
    http_status_code: Optional[int] = None
    provider_message_id: Optional[str] = None
    error_message: Optional[str] = None
    duration_ms: Optional[int] = None
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# ---------- Test request ----------
class NotificationTestRequest(BaseModel):
    event_type: str = "notifications.test"
    entity_type: str = "system"
    entity_id: str = "test"
    payload_json: dict = Field(default_factory=lambda: {"message": "Hello from PeopleWiseAI!"})
