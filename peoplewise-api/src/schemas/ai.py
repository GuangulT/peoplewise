# src/schemas/ai.py
from __future__ import annotations
from pydantic import BaseModel, Field
from typing import Any, Dict, Generic, List, Optional, TypeVar, Literal

T = TypeVar("T")
ResponseFmt = Literal["markdown", "json"]

class EmployeeFeedbackRequest(BaseModel):
    employee_id: int
    cycle_id: Optional[int] = None
    from_: Optional[str] = Field(default=None, alias="from")
    to:   Optional[str] = None
    tone: Optional[str] = "balanced"
    audience: Optional[str] = "manager"
    use_names: Optional[bool] = True
    # NEW
    format: ResponseFmt = "markdown"

class DepartmentFeedbackRequest(BaseModel):
    department: str
    from_: Optional[str] = Field(default=None, alias="from")
    to:   Optional[str] = None
    tone: Optional[str] = "balanced"
    audience: Optional[str] = "manager"
    use_names: Optional[bool] = True
    # NEW
    format: ResponseFmt = "markdown"

class DraftReviewRequest(BaseModel):
    employee_id: Optional[int] = True
    bullets: List[str]
    tone: Optional[str] = "supportive"
    audience: Optional[str] = Field(default="manager", pattern="^(employee|manager|hr)$")
    use_names: Optional[bool] = True

class SuccessResponse(BaseModel):
    success: bool = True
    message: Optional[str] = None
    data: Optional[dict] = None

class ChatRequest(BaseModel):
    message: str
    from_: Optional[str] = Field(default=None, alias="from")
    to:    Optional[str] = None
    department: Optional[str] = None
    # NEW
    format: ResponseFmt = "json"  # "json" returns structured tables/objects

class ChatAnswer(BaseModel):
    answer: str
    sources: Optional[List[str]] = None
    model: Optional[str] = None

# --------- NEW: simple resume inputs (used by endpoints below) ----------
class ScreenJobIn(BaseModel):
    filters: Dict[str, Any] = Field(default_factory=dict)  # {"min_years": 3, "must_have": ["python","react"]}

class ResumeMatchReport(BaseModel):
    application_id: int
    score: float
    skills_match: Dict[str, Any]
    education: Dict[str, Any]
    experience_years: float
    notes: List[str] = Field(default_factory=list)