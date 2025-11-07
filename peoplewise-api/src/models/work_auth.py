from __future__ import annotations
import enum
from datetime import date
from sqlalchemy import String, Integer, ForeignKey, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db.base import Base, TimestampMixin


class WorkAuthStatusEnum(str, enum.Enum):
    valid = "valid"
    expiring = "expiring"
    expired = "expired"
    pending = "pending"


class WorkAuthorization(Base, TimestampMixin):
    __tablename__ = "work_authorization"

    wa_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employee.employee_id"), nullable=False)
    document_type: Mapped[str] = mapped_column(String(80), nullable=False)  # e.g., H1B, EAD, Visa
    document_number: Mapped[str | None] = mapped_column(String(120))
    country: Mapped[str] = mapped_column(String(2), nullable=False)  # ISO2
    issued_at: Mapped[date | None] = mapped_column(nullable=True)
    expires_at: Mapped[date | None] = mapped_column(nullable=True)
    status: Mapped[WorkAuthStatusEnum] = mapped_column(Enum(WorkAuthStatusEnum), default=WorkAuthStatusEnum.valid)

    employee = relationship("Employee")
