# src/models/recruitment.py
from __future__ import annotations

from datetime import datetime, date
from typing import Optional, List
import enum

from sqlalchemy import (
    Integer, String, Boolean, ForeignKey, Date, DateTime, Text, Numeric,
    Enum as SAEnum, UniqueConstraint
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from src.db.base import Base, TimestampMixin


# ──────────────────────────────────────────────────────────────────────────────
# Enums
# ──────────────────────────────────────────────────────────────────────────────
class JobOpeningStatusEnum(str, enum.Enum):
    DRAFT = "draft"
    OPEN = "open"
    CLOSED = "closed"
    ARCHIVED = "archived"


class EmploymentTypeEnum(str, enum.Enum):
    FULL_TIME = "full_time"
    PART_TIME = "part_time"
    CONTRACT = "contract"
    INTERNSHIP = "internship"
    TEMPORARY = "temporary"


# ──────────────────────────────────────────────────────────────────────────────
# Job Opening + Requirements + AI Screening (as you had)
# ──────────────────────────────────────────────────────────────────────────────
class JobOpening(Base, TimestampMixin):
    __tablename__ = "job_opening"

    opening_id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)

    job_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("job.job_id", ondelete="SET NULL"), nullable=True, index=True
    )
    # Avoid back_populates unless Job.openings is defined to prevent mapper errors
    job = relationship("Job")

    department_id: Mapped[Optional[int]] = mapped_column(
        Integer, ForeignKey("department.department_id"), nullable=True
    )
    department = relationship("Department")

    location_name: Mapped[Optional[str]] = mapped_column(String(255))
    employment_type: Mapped[EmploymentTypeEnum] = mapped_column(
        SAEnum(EmploymentTypeEnum, name="employment_type_enum"), nullable=False
    )
    status: Mapped[JobOpeningStatusEnum] = mapped_column(
        SAEnum(JobOpeningStatusEnum, name="job_opening_status_enum"),
        default=JobOpeningStatusEnum.DRAFT,
        nullable=False,
        index=True,
    )
    posted_date: Mapped[Optional[date]] = mapped_column(Date)
    closing_date: Mapped[Optional[date]] = mapped_column(Date)
    salary_min: Mapped[Optional[float]] = mapped_column(Numeric(10, 2))
    salary_max: Mapped[Optional[float]] = mapped_column(Numeric(10, 2))
    salary_currency: Mapped[Optional[str]] = mapped_column(String(3))
    experience_required: Mapped[Optional[str]] = mapped_column(String(100))
    created_by_user_id: Mapped[Optional[int]] = mapped_column(Integer)

    requirements: Mapped[List["JobRequirement"]] = relationship(
        "JobRequirement", back_populates="job_opening", cascade="all, delete-orphan"
    )
    ai_screening_results = relationship(
        "AIScreeningResult", back_populates="job_opening", cascade="all, delete-orphan"
    )


class JobRequirement(Base, TimestampMixin):
    __tablename__ = "job_requirements"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    job_opening_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("job_opening.opening_id", ondelete="CASCADE"), nullable=False, index=True
    )
    requirement_text: Mapped[str] = mapped_column(String(500), nullable=False)
    is_nice_to_have: Mapped[bool] = mapped_column(Boolean, default=False, nullable=False)

    job_opening = relationship("JobOpening", back_populates="requirements")

class AIScreeningResult(Base, TimestampMixin):
    __tablename__ = "ai_screening_results"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    job_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("job_opening.opening_id", ondelete="CASCADE"), nullable=False, index=True
    )
    resume_document_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("documents.id", ondelete="CASCADE"), nullable=False
    )
    confidence_score: Mapped[int] = mapped_column(Integer, nullable=False)
    reasoning: Mapped[Optional[str]] = mapped_column(Text)
    approved: Mapped[bool] = mapped_column(Boolean, nullable=False)

    job_opening = relationship("JobOpening")

    # 🔧 Add this line to match Document.ai_screening_results back_populates
    resume_document = relationship("Document", back_populates="ai_screening_results")

    # Avoid back_populates to Document unless that attr definitely exists
    # resume_document = relationship("Document")


# ──────────────────────────────────────────────────────────────────────────────
# Applications & Candidate Rankings (match your existing DB tables)
# ──────────────────────────────────────────────────────────────────────────────
class Application(Base):
    __tablename__ = "application"

    application_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    opening_id: Mapped[int] = mapped_column(Integer, ForeignKey("job_opening.opening_id"), nullable=False, index=True)

    candidate_name: Mapped[str] = mapped_column(Text, nullable=False)
    candidate_email: Mapped[Optional[str]] = mapped_column(Text)
    source: Mapped[Optional[str]] = mapped_column(Text)
    applied_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), nullable=False)

    resumes: Mapped[List["ApplicationResume"]] = relationship(
        "ApplicationResume", back_populates="application", cascade="all, delete-orphan"
    )
    stages: Mapped[List["ApplicationStage"]] = relationship(
        "ApplicationStage", back_populates="application", cascade="all, delete-orphan"
    )


class ApplicationResume(Base):
    __tablename__ = "application_resume"

    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    application_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("application.application_id", ondelete="CASCADE"), nullable=False, index=True
    )
    file_name: Mapped[Optional[str]] = mapped_column(Text)
    content_text: Mapped[Optional[str]] = mapped_column(Text)
    uploaded_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))

    application = relationship("Application", back_populates="resumes")


class ApplicationStage(Base):
    __tablename__ = "application_stage"

    application_id: Mapped[int] = mapped_column(
        Integer, ForeignKey("application.application_id", ondelete="CASCADE"), primary_key=True
    )
    stage_name: Mapped[str] = mapped_column(Text, primary_key=True)
    entered_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), primary_key=True)
    exited_at: Mapped[Optional[datetime]] = mapped_column(DateTime(timezone=True))
    decision: Mapped[Optional[str]] = mapped_column(Text)

    application = relationship("Application", back_populates="stages")


class CandidateRanking(Base):
    __tablename__ = "candidateranking"

    candidate_ranking_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    job_id: Mapped[int] = mapped_column(Integer, ForeignKey("job.job_id"), nullable=False, index=True)
    candidate_name: Mapped[str] = mapped_column(String(100), nullable=False)
    candidate_email: Mapped[Optional[str]] = mapped_column(String(100))
    ranking_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False)
    ranked_date: Mapped[date] = mapped_column(Date, nullable=False)

    __table_args__ = (
        UniqueConstraint("job_id", "candidate_name", "ranked_date", name="uq_rank_once_per_day"),
    )
