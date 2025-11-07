# src/models/salary.py
from __future__ import annotations

from datetime import date, datetime
from decimal import Decimal
from typing import Optional

from sqlalchemy import Integer, Date, ForeignKey, Numeric, Text, DateTime, Index
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy.dialects.postgresql import CHAR

from src.db.base import Base


class SalaryRow(Base):
    __tablename__ = "salary"

    salary_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employee.employee_id"), nullable=False, index=True)
    amount: Mapped[Decimal] = mapped_column(Numeric(10, 2, asdecimal=True), nullable=False)
    effective_date: Mapped[date] = mapped_column(Date, nullable=False, index=True)

    __table_args__ = (
        Index("ix_salary_emp_date", "employee_id", "effective_date"),
        {"extend_existing": True},
    )
    # 🚑 Force mapper to ONLY use actual DB columns (avoids ghost created_at/updated_at)
    __mapper_args__ = {
        "include_properties": ["salary_id", "employee_id", "amount", "effective_date"]
    }


class SalaryAllowanceRow(Base):
    __tablename__ = "salary_allowance"

    allowance_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employee.employee_id"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2, asdecimal=True), nullable=False)
    currency: Mapped[str] = mapped_column(CHAR(3), nullable=False)  # DB default: 'USD'
    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    effective_to: Mapped[Optional[date]] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    __table_args__ = ({"extend_existing": True},)


class SalaryDeductionRow(Base):
    __tablename__ = "salary_deduction"

    deduction_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employee.employee_id"), nullable=False, index=True)
    name: Mapped[str] = mapped_column(Text, nullable=False)
    amount: Mapped[Decimal] = mapped_column(Numeric(12, 2, asdecimal=True), nullable=False)
    currency: Mapped[str] = mapped_column(CHAR(3), nullable=False)  # DB default: 'USD'
    effective_from: Mapped[date] = mapped_column(Date, nullable=False)
    effective_to: Mapped[Optional[date]] = mapped_column(Date)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    __table_args__ = ({"extend_existing": True},)
