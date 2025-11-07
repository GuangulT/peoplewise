from __future__ import annotations
import enum
from datetime import datetime, timezone, date
from decimal import Decimal

from sqlalchemy import String, Integer, ForeignKey, Enum, Text, Numeric, DateTime
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db.base import Base, TimestampMixin


class AssetStatusEnum(str, enum.Enum):
    in_stock = "in_stock"
    assigned = "assigned"
    lost = "lost"
    retired = "retired"
    maintenance = "maintenance"


class Asset(Base, TimestampMixin):
    __tablename__ = "asset"

    asset_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    tag: Mapped[str] = mapped_column(String(64), unique=True, nullable=False)
    type: Mapped[str] = mapped_column(String(50), nullable=False)  # laptop, phone, monitor...
    model: Mapped[str | None] = mapped_column(String(100))
    serial: Mapped[str | None] = mapped_column(String(100))
    purchase_date: Mapped[date | None] = mapped_column(nullable=True)
    cost: Mapped[Decimal | None] = mapped_column(Numeric(12, 2), nullable=True)
    status: Mapped[AssetStatusEnum] = mapped_column(Enum(AssetStatusEnum), default=AssetStatusEnum.in_stock)
    notes: Mapped[str | None] = mapped_column(Text())

    assignments = relationship("AssetAssignment", back_populates="asset", cascade="all, delete-orphan")


class AssetAssignment(Base, TimestampMixin):
    __tablename__ = "asset_assignment"

    assignment_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    asset_id: Mapped[int] = mapped_column(ForeignKey("asset.asset_id"), nullable=False)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employee.employee_id"), nullable=False)
    assigned_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
    returned_at: Mapped[datetime | None] = mapped_column(DateTime(timezone=True))
    condition_notes: Mapped[str | None] = mapped_column(Text())

    asset = relationship("Asset", back_populates="assignments")
    employee = relationship("Employee")
