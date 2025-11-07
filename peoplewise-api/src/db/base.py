from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy import Column, DateTime, func
from sqlalchemy.orm import Mapped, mapped_column
from datetime import datetime
from typing import TYPE_CHECKING

# Using type annotation for mapped_column for SQLAlchemy 2.0 style if preferred
# from typing_extensions import Annotated
# from sqlalchemy.orm import mapped_column
# import datetime

# intpk = Annotated[int, mapped_column(primary_key=True)]
# timestamp = Annotated[datetime.datetime, mapped_column(nullable=False, server_default=func.now())]


# Let's make TimestampMixin a true mixin class
class TimestampMixin:
    created_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True), server_default=func.now(), nullable=False
    )
    updated_at: Mapped[datetime] = mapped_column(
        DateTime(timezone=True),
        server_default=func.now(),
        onupdate=func.now(),
        nullable=False,
    )


# And keep Base simple or use CustomBase if it has other class-level configs/methods.
# For this task, a simple Base is enough, and TimestampMixin can be inherited by models.
Base = declarative_base()


# Import all models here to ensure they are registered with Base.metadata
# This is crucial for Alembic autogenerate to detect all tables.
def import_models():
    """Import all models to register them with Base.metadata"""
    from src.models.user import User, Role, Tenant
    from src.models.location import Region, Country, Location
    from src.models.department import Department, Job
    from src.models.employee import Employee
    from src.models.document import Document
    from src.models.leave import (
        LeaveType,
        LeavePolicy,
        EmployeeLeaveBalance,
        LeaveRequest,
    )
    from src.models.payroll import (
        Salary, CompensationReview, Bonus, SalaryAllowance, SalaryDeduction,
        PayrollRun, Payslip, PayslipAllowanceEntry, PayslipDeductionEntry
    )
    from src.models.recruitment import JobOpening, JobRequirement
    from src.models.performance import (
        PayGrade, Objective, SelfAssessment, ManagerReview,
        PerformanceScore, SkillGap, SentimentAnalysis, CandidateRanking
    )
    from src.models.audit import AuditLog, EmployeeMedia
    
    return {
        'User': User, 'Role': Role, 'Tenant': Tenant,
        'Region': Region, 'Country': Country, 'Location': Location,
        'PayGrade': PayGrade, 'Department': Department, 'Job': Job,
        'Employee': Employee, 'Document': Document,
        'LeaveType': LeaveType, 'LeavePolicy': LeavePolicy,
        'EmployeeLeaveBalance': EmployeeLeaveBalance, 'LeaveRequest': LeaveRequest,
        'Salary': Salary, 'CompensationReview': CompensationReview, 'Bonus': Bonus,
        'SalaryAllowance': SalaryAllowance, 'SalaryDeduction': SalaryDeduction,
        'PayrollRun': PayrollRun, 'Payslip': Payslip,
        'PayslipAllowanceEntry': PayslipAllowanceEntry, 'PayslipDeductionEntry': PayslipDeductionEntry,
        'JobOpening': JobOpening, 'JobRequirement': JobRequirement,
        'Objective': Objective, 'SelfAssessment': SelfAssessment, 'ManagerReview': ManagerReview,
        'PerformanceScore': PerformanceScore, 'SkillGap': SkillGap, 'SentimentAnalysis': SentimentAnalysis,
        'CandidateRanking': CandidateRanking, 'AuditLog': AuditLog, 'EmployeeMedia': EmployeeMedia
    }


# Call import_models to register all models
# ALL_MODELS = import_models()  # Still has circular import issue, will be loaded by database.py

# You can optionally create a function or variable that holds all model classes
# e.g., ALL_MODELS = [User, Role, Tenant, Department, Job, Employee]
# This isn't strictly necessary for Base.metadata to work if they are imported.
