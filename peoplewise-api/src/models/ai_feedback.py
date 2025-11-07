# src/models/ai_feedback.py
from __future__ import annotations
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, Date, Text, JSON, String, DateTime, ForeignKey
from datetime import datetime, timezone
from src.db.base import Base

class AIPerfFeedback(Base):
    __tablename__ = "ai_perf_feedback"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    employee_id: Mapped[int] = mapped_column(ForeignKey("employee.employee_id", ondelete="CASCADE"))
    period_start: Mapped[Date | None]
    period_end: Mapped[Date | None]
    summary: Mapped[str | None] = mapped_column(Text)
    strengths: Mapped[dict | None] = mapped_column(JSON)
    gaps: Mapped[dict | None] = mapped_column(JSON)
    recommendations: Mapped[dict | None] = mapped_column(JSON)
    risk_level: Mapped[str | None] = mapped_column(String(16))
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
