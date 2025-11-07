from __future__ import annotations
import enum
from datetime import date
from sqlalchemy import String, Integer, ForeignKey, Enum
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db.base import Base, TimestampMixin


class CertificationStatusEnum(str, enum.Enum):
    active = "active"
    expired = "expired"
    revoked = "revoked"


class Certification(Base, TimestampMixin):
    __tablename__ = "certification"

    cert_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employee.employee_id"), nullable=False)
    name: Mapped[str] = mapped_column(String(120), nullable=False)
    issuer: Mapped[str | None] = mapped_column(String(120))
    license_no: Mapped[str | None] = mapped_column(String(120))
    issued_at: Mapped[date | None] = mapped_column(nullable=True)
    expires_at: Mapped[date | None] = mapped_column(nullable=True)
    status: Mapped[CertificationStatusEnum] = mapped_column(Enum(CertificationStatusEnum), default=CertificationStatusEnum.active)

    employee = relationship("Employee")
