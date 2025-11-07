# src/models/ai_candidate_score.py
from __future__ import annotations
from sqlalchemy.orm import Mapped, mapped_column
from sqlalchemy import Integer, Numeric, Text, JSON, DateTime, ForeignKey
from datetime import datetime, timezone
from src.db.base import Base

class AICandidateScore(Base):
    __tablename__ = "ai_candidate_score"
    id: Mapped[int] = mapped_column(Integer, primary_key=True, autoincrement=True)
    opening_id: Mapped[int] = mapped_column(ForeignKey("job_opening.opening_id", ondelete="CASCADE"))
    application_id: Mapped[int] = mapped_column(ForeignKey("application.application_id", ondelete="CASCADE"))
    match_score: Mapped[float] = mapped_column(Numeric(5,2))
    strengths: Mapped[str | None] = mapped_column(Text)        # store as plain text summary
    gaps: Mapped[str | None] = mapped_column(Text)             # store as plain text summary
    keywords: Mapped[dict | None] = mapped_column(JSON)        # skill hits etc.
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))
