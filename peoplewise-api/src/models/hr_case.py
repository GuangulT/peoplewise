# src/models/hr_case.py
from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum as PyEnum

from sqlalchemy import (
    String,
    Integer,
    ForeignKey,
    Enum,           # SQLAlchemy Enum type
    Text,
    DateTime,
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db.base import Base, TimestampMixin


class HRCaseCategoryEnum(str, PyEnum):
    grievance = "grievance"
    investigation = "investigation"
    accomodation = "accomodation"
    conduct = "conduct"
    other = "other"


class HRCaseStatusEnum(str, PyEnum):
    open = "open"
    in_progress = "in_progress"
    resolved = "resolved"
    closed = "closed"
    on_hold = "on_hold"


class HRCase(Base, TimestampMixin):
    __tablename__ = "hr_case"

    case_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)

    employee_id: Mapped[int] = mapped_column(
        ForeignKey("employee.employee_id"), nullable=False
    )

    # Store as VARCHAR via native_enum=False to avoid PG enum type
    category: Mapped[HRCaseCategoryEnum] = mapped_column(
        Enum(HRCaseCategoryEnum, native_enum=False, length=32),
        nullable=False,
    )

    priority: Mapped[int] = mapped_column(Integer, default=3)  # 1 = high ... 5 = low

    status: Mapped[HRCaseStatusEnum] = mapped_column(
        Enum(HRCaseStatusEnum, native_enum=False, length=32),
        default=HRCaseStatusEnum.open,
        nullable=False,
    )

    title: Mapped[str] = mapped_column(String(200), nullable=False)
    description: Mapped[str | None] = mapped_column(Text())

    assigned_to_employee_id: Mapped[int | None] = mapped_column(
        ForeignKey("employee.employee_id")
    )

    opened_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        default=lambda: datetime.now(timezone.utc),
        nullable=False,
    )
    closed_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))

    # Relationships
    employee = relationship("Employee", foreign_keys=[employee_id])
    assigned_to = relationship("Employee", foreign_keys=[assigned_to_employee_id])

    def __repr__(self) -> str:  # optional, handy for logs
        return f"<HRCase case_id={self.case_id} status={self.status} category={self.category}>"
