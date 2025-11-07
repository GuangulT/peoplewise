# src/schemas/ai_resume.py
from pydantic import BaseModel, Field
from typing import List, Dict, Optional

class ScreenJobIn(BaseModel):
    filters: Dict = Field(default_factory=dict)  # e.g. {"min_score": 70}

class RankedCandidate(BaseModel):
    application_id: int
    candidate_name: str
    score: float
    strengths: List[str] = Field(default_factory=list)
    gaps: List[str] = Field(default_factory=list)

class MatchReport(BaseModel):
    application_id: int
    opening_id: int
    score: float
    skills_match: Dict[str, float]
    education: Dict[str, float] = Field(default_factory=dict)
    notes: List[str] = Field(default_factory=list)
