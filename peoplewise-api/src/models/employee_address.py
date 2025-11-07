from __future__ import annotations

from datetime import date, datetime, timezone
from enum import Enum as PyEnum
from typing import Optional

from sqlalchemy import Integer, String, Boolean, Date, DateTime, ForeignKey, Index
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db.base import Base, TimestampMixin


class AddressTypeEnum(str, PyEnum):
    home = "home"
    mailing = "mailing"
    emergency = "emergency"
    other = "other"


class EmployeeAddress(Base, TimestampMixin):
    """
    Employee postal addresses (home, mailing, emergency, etc.).
    """
    __tablename__ = "employee_address"

    address_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employee.employee_id", ondelete="CASCADE"), nullable=False)

    type: Mapped[AddressTypeEnum] = mapped_column(default=AddressTypeEnum.home)
    line1: Mapped[str] = mapped_column(String(255), nullable=False)
    line2: Mapped[Optional[str]] = mapped_column(String(255))
    city: Mapped[Optional[str]] = mapped_column(String(100))
    state: Mapped[Optional[str]] = mapped_column(String(100))
    postal_code: Mapped[Optional[str]] = mapped_column(String(20))
    country: Mapped[Optional[str]] = mapped_column(String(2))  # ISO-3166 alpha-2 (e.g., US, CA, GB)

    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    valid_from: Mapped[Optional[date]] = mapped_column(Date)
    valid_to: Mapped[Optional[date]] = mapped_column(Date)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))

    employee = relationship("Employee", backref="addresses", lazy="selectin")

    __table_args__ = (
        Index("ix_employee_address_employee_id", "employee_id"),
    )
