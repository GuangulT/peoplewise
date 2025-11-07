# src/models/job.py
from __future__ import annotations
from sqlalchemy import Integer, String, Text, ForeignKey, Column
from sqlalchemy.orm import relationship, Mapped, mapped_column
from src.db.base import Base

class Job(Base):
    __tablename__ = "job"

    job_id: Mapped[int] = mapped_column(Integer, primary_key=True, index=True)
    job_title: Mapped[str] = mapped_column(String(50), nullable=False, unique=True)
    job_description: Mapped[str | None] = mapped_column(Text, nullable=True)
    pay_grade_id: Mapped[int] = mapped_column(Integer, ForeignKey("paygrade.pay_grade_id"), nullable=False)

    # FK must point to the actual table/column in Postgres
    pay_grade_id    = Column(Integer, ForeignKey("paygrade.pay_grade_id"), nullable=False)

    # relationships
    pay_grade = relationship("PayGrade", back_populates="jobs")

    # keep these only if you really have the relations elsewhere
    employees = relationship("Employee", back_populates="job")        # if Employee.job_id FK exists
    openings  = relationship("JobOpening", back_populates="job")      # if JobOpening.job_id FK exists
