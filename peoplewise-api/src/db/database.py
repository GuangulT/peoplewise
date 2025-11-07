# src/db/database.py
from __future__ import annotations

from typing import AsyncGenerator, Optional
from sqlalchemy.ext.asyncio import AsyncSession, async_sessionmaker, create_async_engine
from src.core.config import settings

# --- Engines ---
DATABASE_URL = settings.DATABASE_URL
if not DATABASE_URL:
    raise ValueError("DATABASE_URL not set in environment variables")

engine = create_async_engine(
    DATABASE_URL,
    future=True,
    pool_pre_ping=True,
    echo=False,
)

# Optional second (read-only / AI) DB; falls back to main if not provided
AI_DATABASE_URL: Optional[str] = getattr(settings, "AI_DATABASE_URL", None) or DATABASE_URL
ai_engine = create_async_engine(
    AI_DATABASE_URL,
    future=True,
    pool_pre_ping=True,
    echo=False,
)

# --- Sessionmakers ---
SessionLocal = async_sessionmaker(engine, expire_on_commit=False, class_=AsyncSession)
AISessionLocal = async_sessionmaker(ai_engine, expire_on_commit=False, class_=AsyncSession)

# --- Import *all* models so SQLAlchemy sees them before use ---
# NOTE: Do NOT import FastAPIUser from src.models.user; it is defined in src.models.fastapi_user.
from src.models.user import Role, Tenant  # noqa: F401
from src.models.fastapi_user import FastAPIUser  # noqa: F401

from src.models.location import Region, Country, Location  # noqa: F401
from src.models.department import Department 
from src.schemas.department_minimal import DepartmentReadMinimal 
from src.schemas.employee_minimal import EmployeeReadMinimal# noqa: F401
from src.models.job import Job
from src.models.employee import Employee  # noqa: F401
from src.models.document import Document  # noqa: F401
from src.models.leave import LeaveType, LeavePolicy, EmployeeLeaveBalance, LeaveRequest  # noqa: F401
from src.models.payroll import (
    Salary, CompensationReview, Bonus, SalaryAllowance, SalaryDeduction,
    PayrollRun, Payslip, PayslipAllowanceEntry, PayslipDeductionEntry
)  # noqa: F401
from src.models.recruitment import JobOpening, JobRequirement  # noqa: F401
from src.models.performance import (
    PayGrade, Objective, SelfAssessment, ManagerReview,
    PerformanceScore, SkillGap, SentimentAnalysis
)  # noqa: F401
from src.models.audit import AuditLog, EmployeeMedia  # noqa: F401

# --- Dependencies ---
async def get_db() -> AsyncGenerator[AsyncSession, None]:
    """Default application DB session."""
    async with SessionLocal() as session:
        yield session

async def get_ai_db() -> AsyncGenerator[AsyncSession, None]:
    """Read-only AI DB session (or same as default if AI_DATABASE_URL not set)."""
    async with AISessionLocal() as session:
        yield session
