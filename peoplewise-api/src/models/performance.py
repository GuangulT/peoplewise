from sqlalchemy import Column, Integer, String, Text, Date, Numeric, SmallInteger, UniqueConstraint, ForeignKey
from sqlalchemy.orm import relationship, Mapped, mapped_column
from datetime import date
from typing import Optional, List, TYPE_CHECKING
from src.db.base import Base, TimestampMixin

if TYPE_CHECKING:
    from src.models.department import Job
    from src.models.employee import Employee


class PayGrade(Base):
    __tablename__ = "paygrade"

    pay_grade_id = mapped_column(Integer, primary_key=True)
    grade_name     = Column(String(20), nullable=False, unique=True)
    min_salary     = Column(Numeric(10, 2), nullable=False)
    max_salary     = Column(Numeric(10, 2), nullable=False)

    # inverse to Job.pay_grade (defined below)
    jobs = relationship("Job", back_populates="pay_grade")

class Objective(Base, TimestampMixin):
    __tablename__ = "objective"
    
    objective_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(Integer, ForeignKey("employee.employee_id"), nullable=False)
    manager_id: Mapped[int] = mapped_column(Integer, ForeignKey("employee.employee_id"), nullable=False)
    objective_text: Mapped[str] = mapped_column(Text, nullable=False)
    due_date: Mapped[Optional[date]] = mapped_column(Date, nullable=True)
    
    # Relationships
    employee: Mapped["Employee"] = relationship("Employee", foreign_keys=[employee_id], back_populates="objectives")
    manager: Mapped["Employee"] = relationship("Employee", foreign_keys=[manager_id], back_populates="managed_objectives")
    self_assessments: Mapped[List["SelfAssessment"]] = relationship("SelfAssessment", back_populates="objective")
    manager_reviews: Mapped[List["ManagerReview"]] = relationship("ManagerReview", back_populates="objective")


class SelfAssessment(Base, TimestampMixin):
    __tablename__ = "selfassessment"
    
    self_assessment_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    objective_id: Mapped[int] = mapped_column(Integer, ForeignKey("objective.objective_id"), nullable=False)
    self_rating: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    comments: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    submission_date: Mapped[date] = mapped_column(Date, nullable=False)
    
    # Relationships
    objective: Mapped["Objective"] = relationship("Objective", back_populates="self_assessments")


class ManagerReview(Base, TimestampMixin):
    __tablename__ = "managerreview"
    
    manager_review_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    objective_id: Mapped[int] = mapped_column(Integer, ForeignKey("objective.objective_id"), nullable=False)
    manager_id: Mapped[int] = mapped_column(Integer, ForeignKey("employee.employee_id"), nullable=False)
    manager_rating: Mapped[Optional[int]] = mapped_column(Integer, nullable=True)
    comments: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    review_date: Mapped[date] = mapped_column(Date, nullable=False)
    
    # Relationships
    objective: Mapped["Objective"] = relationship("Objective", back_populates="manager_reviews")
    manager: Mapped["Employee"] = relationship("Employee", back_populates="manager_reviews_given")


class PerformanceScore(Base, TimestampMixin):
    __tablename__ = "performancescore"
    
    performance_score_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(Integer, ForeignKey("employee.employee_id"), nullable=False)
    review_year: Mapped[int] = mapped_column(SmallInteger, nullable=False)
    score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False)
    
    __table_args__ = (UniqueConstraint('employee_id', 'review_year', name='unique_employee_year'),)
    
    # Relationships
    employee: Mapped["Employee"] = relationship("Employee", back_populates="performance_scores")


class SkillGap(Base, TimestampMixin):
    __tablename__ = "skillgap"
    
    skill_gap_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(Integer, ForeignKey("employee.employee_id"), nullable=False)
    skill_name: Mapped[str] = mapped_column(String(100), nullable=False)
    gap_level: Mapped[int] = mapped_column(Integer, nullable=False)
    comments: Mapped[Optional[str]] = mapped_column(Text, nullable=True)
    
    # Relationships
    employee: Mapped["Employee"] = relationship("Employee", back_populates="skill_gaps")


class SentimentAnalysis(Base, TimestampMixin):
    __tablename__ = "sentimentanalysis"
    
    sentiment_id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(Integer, ForeignKey("employee.employee_id"), nullable=False)
    sentiment_score: Mapped[float] = mapped_column(Numeric(5, 2), nullable=False)
    sentiment_label: Mapped[Optional[str]] = mapped_column(String(20), nullable=True)
    analysis_date: Mapped[date] = mapped_column(Date, nullable=False)
    
    # Relationships
    employee: Mapped["Employee"] = relationship("Employee", back_populates="sentiment_analyses")
