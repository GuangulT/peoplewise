from sqlalchemy import (
    Column,
    Integer,
    String,
    ForeignKey,
    Date,
    Numeric,
    Text,
    Enum,
)
from sqlalchemy.orm import relationship, Mapped, mapped_column
from datetime import date as DateType
from typing import List, Optional, TYPE_CHECKING
import enum

from src.db.base import Base, TimestampMixin


class PayFrequencyEnum(enum.Enum):
    """Enumeration for pay frequency types."""
    WEEKLY = "weekly"
    BIWEEKLY = "biweekly"
    MONTHLY = "monthly"
    ANNUALLY = "annually"

if TYPE_CHECKING:
    from src.models.employee import Employee


class Salary(Base, TimestampMixin):
    __tablename__ = "salary"

    salary_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employee.employee_id"), nullable=False)
    amount: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    effective_date: Mapped[DateType] = mapped_column(Date, nullable=False)

    # Relationships
    employee = relationship("Employee", back_populates="salaries")


class CompensationReview(Base, TimestampMixin):
    __tablename__ = "compensationreview"

    review_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("employee.employee_id"), nullable=False
    )
    manager_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("employee.employee_id"), nullable=False
    )
    review_date: Mapped[DateType] = mapped_column(Date, nullable=False)
    raise_amount: Mapped[Optional[float]] = mapped_column(Numeric(10, 2), nullable=True)
    bonus_amount: Mapped[Optional[float]] = mapped_column(Numeric(10, 2), nullable=True)
    comments: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    employee: Mapped["Employee"] = relationship("Employee", foreign_keys=[employee_id])
    manager: Mapped["Employee"] = relationship("Employee", foreign_keys=[manager_id])


class Bonus(Base, TimestampMixin):
    __tablename__ = "bonus"

    bonus_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("employee.employee_id"), nullable=False
    )
    bonus_amount: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    bonus_date: Mapped[DateType] = mapped_column(Date, nullable=False)
    bonus_type: Mapped[Optional[str]] = mapped_column(String(50), nullable=True)
    description: Mapped[Optional[str]] = mapped_column(Text, nullable=True)

    # Relationships
    employee: Mapped["Employee"] = relationship("Employee")


class SalaryAllowance(Base, TimestampMixin):
    __tablename__ = "salaryallowance"
    
    allowance_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(Integer, ForeignKey("employee.employee_id"), nullable=False)
    allowance_name: Mapped[str] = mapped_column(String(100), nullable=False)
    amount: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    effective_date: Mapped[DateType] = mapped_column(Date, nullable=False)
    
    # Relationships
    employee: Mapped["Employee"] = relationship("Employee")


class SalaryDeduction(Base, TimestampMixin):
    __tablename__ = "salarydeduction"
    
    deduction_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(Integer, ForeignKey("employee.employee_id"), nullable=False)
    deduction_name: Mapped[str] = mapped_column(String(100), nullable=False)
    amount: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    effective_date: Mapped[DateType] = mapped_column(Date, nullable=False)
    
    # Relationships
    employee: Mapped["Employee"] = relationship("Employee")


class PayrollRunStatusEnum(enum.Enum):
    """Enumeration for payroll run status types."""
    DRAFT = "draft"
    PROCESSING = "processing"
    COMPLETED = "completed"
    CANCELLED = "cancelled"


class PayrollRun(Base, TimestampMixin):
    __tablename__ = "payrollrun"
    
    payroll_run_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    pay_period_start: Mapped[DateType] = mapped_column(Date, nullable=False)
    pay_period_end: Mapped[DateType] = mapped_column(Date, nullable=False)
    pay_date: Mapped[DateType] = mapped_column(Date, nullable=False)
    status: Mapped[PayrollRunStatusEnum] = mapped_column(Enum(PayrollRunStatusEnum), nullable=False)
    
    # Relationships
    payslips: Mapped[List["Payslip"]] = relationship("Payslip", back_populates="payroll_run")


class Payslip(Base, TimestampMixin):
    __tablename__ = "payslip"
    
    payslip_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(Integer, ForeignKey("employee.employee_id"), nullable=False)
    payroll_run_id: Mapped[int] = mapped_column(Integer, ForeignKey("payrollrun.payroll_run_id"), nullable=False)
    gross_pay: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    total_allowances: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, default=0)
    total_deductions: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False, default=0)
    net_pay: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    
    # Relationships
    employee: Mapped["Employee"] = relationship("Employee")
    payroll_run: Mapped["PayrollRun"] = relationship("PayrollRun", back_populates="payslips")
    allowance_entries: Mapped[List["PayslipAllowanceEntry"]] = relationship("PayslipAllowanceEntry", back_populates="payslip")
    deduction_entries: Mapped[List["PayslipDeductionEntry"]] = relationship("PayslipDeductionEntry", back_populates="payslip")


class PayslipAllowanceEntry(Base, TimestampMixin):
    __tablename__ = "payslipallowanceentry"
    
    entry_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    payslip_id: Mapped[int] = mapped_column(Integer, ForeignKey("payslip.payslip_id"), nullable=False)
    allowance_name: Mapped[str] = mapped_column(String(100), nullable=False)
    amount: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    
    # Relationships
    payslip: Mapped["Payslip"] = relationship("Payslip", back_populates="allowance_entries")


class PayslipDeductionEntry(Base, TimestampMixin):
    __tablename__ = "payslipdeductionentry"
    
    entry_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    payslip_id: Mapped[int] = mapped_column(Integer, ForeignKey("payslip.payslip_id"), nullable=False)
    deduction_name: Mapped[str] = mapped_column(String(100), nullable=False)
    amount: Mapped[float] = mapped_column(Numeric(10, 2), nullable=False)
    
    # Relationships
    payslip: Mapped["Payslip"] = relationship("Payslip", back_populates="deduction_entries")