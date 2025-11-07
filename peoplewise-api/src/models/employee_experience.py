from __future__ import annotations
from datetime import datetime, timezone
from typing import Optional

from sqlalchemy import (
    Integer, String, Text, Boolean, Date, DateTime, ForeignKey, CheckConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db.base import Base, TimestampMixin

from sqlalchemy.orm import Mapped, mapped_column, relationship as orm_relationship
#                                                ^^^^^^^^^^^^^^^^^^^^^^^^^^^^^^

class EmployeeEmergencyContact(Base, TimestampMixin):
    __tablename__ = "employee_emergency_contact"

    contact_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employee.employee_id", ondelete="CASCADE"), nullable=False)

    full_name: Mapped[str] = mapped_column(String(200), nullable=False)
    # rename the column attribute to avoid shadowing
    relation: Mapped[str] = mapped_column(String(32), nullable=False)  # was: relationship
    phone_primary: Mapped[str] = mapped_column(String(40), nullable=False)
    phone_alt: Mapped[Optional[str]] = mapped_column(String(40))
    email: Mapped[Optional[str]] = mapped_column(String(255))

    address_line1: Mapped[Optional[str]] = mapped_column(String(255))
    address_line2: Mapped[Optional[str]] = mapped_column(String(255))
    city: Mapped[Optional[str]] = mapped_column(String(100))
    state: Mapped[Optional[str]] = mapped_column(String(100))
    postal_code: Mapped[Optional[str]] = mapped_column(String(20))
    country: Mapped[Optional[str]] = mapped_column(String(2))  # ISO-3166-1 alpha-2

    preferred_contact: Mapped[Optional[str]] = mapped_column(String(10))  # 'phone'|'email'
    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    # use the aliased ORM function name
    employee = orm_relationship("Employee", backref="emergency_contacts")


class EmployeeBankAccount(Base, TimestampMixin):
    __tablename__ = "employee_bank_account"

    bank_account_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employee.employee_id", ondelete="CASCADE"), nullable=False)

    account_type: Mapped[str] = mapped_column(String(16), nullable=False)  # 'checking'|'savings'|'other'
    bank_name: Mapped[Optional[str]] = mapped_column(String(120))
    country: Mapped[Optional[str]] = mapped_column(String(2))              # ISO-3166-1 alpha-2
    currency: Mapped[str] = mapped_column(String(3), default="USD", nullable=False)  # ISO-4217

    account_number_encrypted: Mapped[Optional[str]] = mapped_column(Text())
    account_last4: Mapped[Optional[str]] = mapped_column(String(4))
    routing_number: Mapped[Optional[str]] = mapped_column(String(20))
    iban: Mapped[Optional[str]] = mapped_column(String(34))
    swift_bic: Mapped[Optional[str]] = mapped_column(String(11))

    is_primary: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)
    active: Mapped[bool] = mapped_column(Boolean, default=True, nullable=False)

    valid_from: Mapped[Optional[datetime]] = mapped_column(Date())
    valid_to: Mapped[Optional[datetime]] = mapped_column(Date())

    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    updated_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

    employee = relationship("Employee", backref="bank_accounts")

    __table_args__ = (
        CheckConstraint("char_length(currency) = 3", name="ck_eba_currency_len3"),
    )
