from __future__ import annotations

import os
from datetime import datetime

import sqlalchemy as sa
import structlog
from dotenv import load_dotenv
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy.ext.asyncio import create_async_engine
from starlette.responses import Response  # if you need it elsewhere

from src.auth.fastapi_users_setup import fastapi_users, auth_backend
from src.core.config import settings
from src.core.logging_config import configure_logging
from src.middleware.correlation_id import CorrelationIdMiddleware
from src.middleware.error_handler import ErrorHandlerMiddleware
from src.middleware.request_logging import RequestLoggingMiddleware
from src.schemas.fastapi_user_schemas import UserCreate, UserRead, UserUpdate

# Load .env early
load_dotenv()
app = FastAPI(title="PeopleWise API")
# Logging
configure_logging(log_level="INFO")
logger = structlog.get_logger(__name__)
@app.on_event("startup")
async def test_ai_db_connections():
    from src.db.database import async_session
    from src.db.ai_readonly import ai_async_session
    try:
        async with async_session() as db:
            await db.execute("SELECT 1;")
            log.info("main_db_connected", ok=True)
    except Exception as e:
        log.error("main_db_failed", error=str(e))

    try:
        async with ai_async_session() as db:
            await db.execute("SELECT 1;")
            log.info("ai_db_connected", ok=True)
    except Exception as e:
        log.error("ai_db_failed", error=str(e))


# optional root
@app.get("/")
def root():
    return {"service": "PeopleWise AI", "ok": True}

# OpenAPI tags
tags_metadata = [
    {"name": "Authentication V1", "description": "Login, token refresh, and authentication operations"},
    {"name": "Users V1", "description": "User management operations"},
    {"name": "Roles V1", "description": "Role management operations"},
    {"name": "Employees V1", "description": "Employee management operations"},
    {"name": "Employee Documents V1", "description": "Employee document upload and management"},
    {"name": "Documents V1", "description": "General document operations"},
    {"name": "Departments V1", "description": "Department structure and management"},
    {"name": "Payroll V1", "description": "Payroll processing and payslips"},
    {"name": "Job Openings V1", "description": "Recruitment and job posting management"},
    {"name": "Performance V1", "description": "Performance management, objectives, and reviews"},
    {"name": "Job Positions V1", "description": "Job position and role management"},
    {"name": "Pay Grades V1", "description": "Pay grade and salary range management"},
    {"name": "Attendance V1", "description": "Attendance tracking"},
    {"name": "AI V1", "description": "AI assistant endpoints"},
    {"name": "Performance Analytics", "description": "Performance analytics"},
    {"name": "HR Cases V1", "description": "Employee relations cases"},
    {"name": "Assets V1", "description": "Asset inventory and assignments"},
    {"name": "Certifications V1", "description": "Employee certifications & licenses"},
    {"name": "Work Authorizations V1", "description": "Employee work authorization documents"},
]

app = FastAPI(
    title=settings.PROJECT_NAME,
    description="PeopleWise AI - Intelligent Human Resource Management System API",
    version="1.0.0",
    docs_url="/docs",
    redoc_url="/redoc",
    openapi_url="/openapi.json",
    openapi_tags=tags_metadata,
)

# ── Middleware (add once) ──────────────────────────────────────────────────────
app.add_middleware(ErrorHandlerMiddleware)
app.add_middleware(CorrelationIdMiddleware)
app.add_middleware(RequestLoggingMiddleware)

ALLOWED_ORIGINS = [
    "http://localhost:5173", "http://127.0.0.1:5173",
    "http://localhost:3000", "http://127.0.0.1:3000",
    "http://localhost:4173", "http://127.0.0.1:4173",
]
app.add_middleware(
    CORSMiddleware,
    allow_origins=ALLOWED_ORIGINS,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Auth: FastAPI Users ────────────────────────────────────────────────────────
app.include_router(
    fastapi_users.get_auth_router(auth_backend),
    prefix=settings.API_V1_STR + "/auth",
    tags=["Authentication V1"],
)
app.include_router(
    fastapi_users.get_register_router(UserRead, UserCreate),
    prefix=settings.API_V1_STR + "/auth",
    tags=["Authentication V1"],
)
app.include_router(
    fastapi_users.get_reset_password_router(),
    prefix=settings.API_V1_STR + "/auth",
    tags=["Authentication V1"],
)
app.include_router(
    fastapi_users.get_verify_router(UserRead),
    prefix=settings.API_V1_STR + "/auth",
    tags=["Authentication V1"],
)
app.include_router(
    fastapi_users.get_users_router(UserRead, UserUpdate),
    prefix=settings.API_V1_STR + "/users",
    tags=["Users V1"],
)

# ── Domain routers (once each) ────────────────────────────────────────────────
from src.api.v1.endpoints import roles_custom as roles_router_custom
app.include_router(roles_router_custom.router, prefix=settings.API_V1_STR + "/roles", tags=["Roles V1"])

from src.api.v1.endpoints import employees as employees_router_v1
app.include_router(employees_router_v1.router, prefix=settings.API_V1_STR + "/employees", tags=["Employees V1"])

from src.api.v1.endpoints import documents as documents_api_v1
app.include_router(documents_api_v1.employee_docs_router, prefix=settings.API_V1_STR + "/employees", tags=["Employee Documents V1"])
app.include_router(documents_api_v1.documents_router, prefix=settings.API_V1_STR + "/documents", tags=["Documents V1"])

from src.api.v1.endpoints import departments as departments_router_v1
app.include_router(departments_router_v1.router, prefix=settings.API_V1_STR + "/departments", tags=["Departments V1"])

# Existing leave modules (keep)
from src.api.v1.endpoints import leave_policies as leave_policies_router_v1
from src.api.v1.endpoints import leave_requests as leave_requests_router_v1
from src.api.v1.endpoints import leave_balances as leave_balances_router_v1
from src.api.v1.endpoints import holidays as holidays_router_v1
from src.api.v1.endpoints import leave_adjustments as leave_adjustments_router_v1
from src.api.v1.endpoints import leave_types as leave_types_router_v1

app.include_router(leave_policies_router_v1.router, prefix="/api/v1")
app.include_router(leave_requests_router_v1.router, prefix="/api/v1")
app.include_router(leave_balances_router_v1.router, prefix="/api/v1")
app.include_router(holidays_router_v1.router, prefix="/api/v1")
app.include_router(leave_adjustments_router_v1.router, prefix="/api/v1")
app.include_router(leave_types_router_v1.router, prefix="/api/v1")





from src.api.v1.endpoints import salary as salary_router_v1

app.include_router(salary_router_v1.router, prefix="/api/v1")


from src.api.v1.endpoints import payroll as payroll_router_v1
app.include_router(payroll_router_v1.router, prefix=settings.API_V1_STR + "/payroll", tags=["Payroll V1"])

from src.api.v1.endpoints import jobs as jobs_router_v1
app.include_router(jobs_router_v1.router, prefix=settings.API_V1_STR + "/jobs", tags=["Job Openings V1"])

from src.api.v1.endpoints import performance as performance_router_v1
app.include_router(performance_router_v1.router, prefix=settings.API_V1_STR, tags=["Performance V1"])

from src.api.v1.endpoints import job_positions as job_positions_router_v1
app.include_router(job_positions_router_v1.router, prefix=settings.API_V1_STR + "/job-positions", tags=["Job Positions V1"])

from src.api.v1.endpoints import pay_grades as pay_grades_router_v1
app.include_router(pay_grades_router_v1.router, prefix=settings.API_V1_STR + "/pay-grades", tags=["Pay Grades V1"])




# Extra routers
from src.api.v1.endpoints import attendance as attendance_router_v1
app.include_router(attendance_router_v1.router, prefix=settings.API_V1_STR + "/attendance", tags=["Attendance V1"])

from src.api.v1.endpoints import ai as ai_router_v1
app.include_router(ai_router_v1.router, prefix=settings.API_V1_STR + "/ai", tags=["AI V1"])

from src.api.v1.endpoints import performance_management as perf_mgmt_router
app.include_router(perf_mgmt_router.router, prefix=settings.API_V1_STR, tags=["Performance V1"])

from src.api.v1.endpoints import perf_analytics as perf_analytics_router_v1
app.include_router(perf_analytics_router_v1.router, prefix=settings.API_V1_STR + "/performance", tags=["Performance Analytics"])

from src.api.v1.endpoints import hr_cases as hr_cases_router_v1
from src.api.v1.endpoints import assets as assets_router_v1
from src.api.v1.endpoints import certifications as certifications_router_v1
from src.api.v1.endpoints import work_authorizations as work_auth_router_v1

app.include_router(hr_cases_router_v1.router, prefix="/api/v1/hr-cases", tags=["HR Cases V1"])
app.include_router(assets_router_v1.router, prefix="/api/v1/assets", tags=["Assets V1"])
app.include_router(certifications_router_v1.router, prefix="/api/v1/certifications", tags=["Certifications V1"])
app.include_router(work_auth_router_v1.router, prefix="/api/v1/work-authorizations", tags=["Work Authorizations V1"])

from src.api.v1.endpoints import employee_addresses as employee_addresses_router_v1
app.include_router(
    employee_addresses_router_v1.router,
    prefix=settings.API_V1_STR + "/employees",
    tags=["Employees V1"]
)


from src.api.v1.endpoints import users as users_router_v1
app.include_router(users_router_v1.router)

from src.api.v1.endpoints.applications import router as applications_router_v1
from src.api.v1.endpoints.candidate_rankings import router as candidate_rankings_router_v1

app.include_router(applications_router_v1, prefix="/api/v1")
app.include_router(candidate_rankings_router_v1, prefix="/api/v1")

from src.api.v1.endpoints import notifications as notifications_router_v1
app.include_router(notifications_router_v1.router, prefix=settings.API_V1_STR + "/notifications", tags=["Notifications V1"])

from src.api.v1.endpoints import employee_emergency_contacts as employee_emergency_contacts_router_v1
from src.api.v1.endpoints import employee_bank_accounts as employee_bank_accounts_router_v1

from src.api.v1.endpoints import benefit_plan as benefit_plan_router_v1
app.include_router(benefit_plan_router_v1.router)
from src.api.v1.endpoints import benefit_enrollment as benefit_enrollment_router_v1
app.include_router(benefit_enrollment_router_v1.router)
from src.api.v1.endpoints import training as training_router_v1
app.include_router(training_router_v1.router, prefix=settings.API_V1_STR)
from src.api.v1.endpoints import manager as manager_router_v1 
app.include_router(manager_router_v1.router, prefix=settings.API_V1_STR)

app.include_router(
    employee_emergency_contacts_router_v1.router,
    prefix=settings.API_V1_STR + "/employees",
    tags=["Employees V1"]
)
app.include_router(
    employee_bank_accounts_router_v1.router,
    prefix=settings.API_V1_STR + "/employees",
    tags=["Employees V1"]
)


# ── Health & root ─────────────────────────────────────────────────────────────
@app.get("/", tags=["Root"])
async def root():
    return {
        "message": f"Welcome to {settings.PROJECT_NAME}",
        "version": "1.0.0",
        "docs": "/docs",
        "redoc": "/redoc",
    }

@app.get("/health", tags=["Health"])
async def health_check():
    db_status = "unhealthy"
    try:
        engine = create_async_engine(settings.DATABASE_URL, echo=False)
        async with engine.begin() as conn:
            await conn.execute(sa.text("SELECT 1"))
            db_status = "healthy"
        await engine.dispose()
    except Exception as e:
        db_status = f"unhealthy: {str(e)}"

    return {
        "status": "healthy" if db_status == "healthy" else "degraded",
        "version": "1.0.0",
        "timestamp": datetime.now().isoformat(),
        "services": {
            "api": "healthy",
            "database": db_status,
            "redis": "mock",
            "s3": "mock",
        },
    }

@app.get("/api/version", tags=["Version"])
async def api_version():
    return {
        "api_version": "1.0",
        "build": "2024.01.21",
        "supported_versions": ["v1"],
        "deprecations": [],
    }

# ── Lifecycle hooks (no schema rebuilds) ───────────────────────────────────────
@app.on_event("startup")
async def startup_event():
    logger.info("Application startup...")

@app.on_event("shutdown")
async def shutdown_event():
    logger.info("Application shutdown.")
