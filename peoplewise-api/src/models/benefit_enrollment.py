from __future__ import annotations

from datetime import date
from typing import Optional

from sqlalchemy import Integer, Date
from sqlalchemy.orm import Mapped, mapped_column

from src.db.base import Base


class BenefitEnrollment(Base):
    __tablename__ = "benefit_enrollment"

    employee_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    plan_id: Mapped[int] = mapped_column(Integer, primary_key=True)
    start_date: Mapped[date] = mapped_column(Date, primary_key=True)
    end_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
