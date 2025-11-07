from __future__ import annotations

from datetime import date
from typing import TYPE_CHECKING, Optional, List

from sqlalchemy import Integer, String, Date, ForeignKey, Numeric
from sqlalchemy.orm import relationship, Mapped, mapped_column

from src.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from src.models.department import Department, Job
    from src.models.document import Document
    from src.models.audit import EmployeeMedia
    from src.models.performance import (
        Objective, PerformanceScore, SkillGap, SentimentAnalysis, ManagerReview
    )
    from src.models.fastapi_user import FastAPIUser
if TYPE_CHECKING:
    from src.models.payroll import Salary

class Employee(Base, TimestampMixin):
    """
    Matches the actual DB columns you showed:

    employee_id | first_name | last_name | ssn | date_of_birth | email | phone
    hire_date | job_id | department_id | manager_id | current_salary
    """
    __tablename__ = "employee"

    employee_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    first_name: Mapped[str] = mapped_column(String(50), nullable=False)
    last_name: Mapped[str] = mapped_column(String(50), nullable=False)
    ssn: Mapped[str] = mapped_column(String(20), nullable=False, unique=True)
    date_of_birth: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    email: Mapped[str] = mapped_column(String(100), nullable=False, unique=True)
    phone: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    hire_date: Mapped[date] = mapped_column(Date, nullable=False)

    job_id: Mapped[int] = mapped_column(Integer, ForeignKey("job.job_id"), nullable=False)
    department_id: Mapped[int] = mapped_column(Integer, ForeignKey("department.department_id"), nullable=False)
    manager_id: Mapped[Optional[int]] = mapped_column(Integer, ForeignKey("employee.employee_id"), nullable=True)

    current_salary: Mapped[Optional[float]] = mapped_column(Numeric(10, 2), nullable=True)

    # Relationships
    job = relationship("Job", back_populates="employees")
    department: Mapped["Department"] = relationship("Department", back_populates="employees")

    manager: Mapped[Optional["Employee"]] = relationship(
        "Employee",
        remote_side="Employee.employee_id",
        back_populates="reports",
    )
    reports: Mapped[List["Employee"]] = relationship("Employee", back_populates="manager")

    # FastAPI Users account link (optional)
    fastapi_user: Mapped[Optional["FastAPIUser"]] = relationship(
        "FastAPIUser", back_populates="employee", uselist=False
    )

    # Media
    media: Mapped[List["EmployeeMedia"]] = relationship(
    "EmployeeMedia",
    back_populates="employee",
    cascade="all, delete-orphan",
    passive_deletes=True,
    lazy="noload",
    )

    # Performance
    objectives: Mapped[List["Objective"]] = relationship(
        "Objective", foreign_keys="Objective.employee_id", back_populates="employee"
    )
    managed_objectives: Mapped[List["Objective"]] = relationship(
        "Objective", foreign_keys="Objective.manager_id", back_populates="manager"
    )
    manager_reviews_given: Mapped[List["ManagerReview"]] = relationship("ManagerReview", back_populates="manager")
    performance_scores: Mapped[List["PerformanceScore"]] = relationship("PerformanceScore", back_populates="employee")
    skill_gaps: Mapped[List["SkillGap"]] = relationship("SkillGap", back_populates="employee")
    sentiment_analyses: Mapped[List["SentimentAnalysis"]] = relationship("SentimentAnalysis", back_populates="employee")

    # Legacy docs
    documents: Mapped[List["Document"]] = relationship("Document", back_populates="employee", cascade="all, delete-orphan")
    salaries: Mapped[list["Salary"]] = relationship(
        "Salary",
        back_populates="employee",
        cascade="all, delete-orphan",
    )

    fastapi_user: Mapped["FastAPIUser"] = relationship(
        "FastAPIUser",
        back_populates="employee",
        uselist=False,
        passive_deletes=True,
)