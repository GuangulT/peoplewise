from __future__ import annotations
from datetime import datetime, date
from typing import Optional
from pydantic import BaseModel, Field

# Applications
class ApplicationBase(BaseModel):
    opening_id: int
    candidate_name: str
    candidate_email: Optional[str] = None
    source: Optional[str] = None

class ApplicationCreate(ApplicationBase):
    applied_at: Optional[datetime] = None

class ApplicationUpdate(BaseModel):
    candidate_name: Optional[str] = None
    candidate_email: Optional[str] = None
    source: Optional[str] = None

class ApplicationRead(ApplicationBase):
    application_id: int
    applied_at: datetime
    model_config = {"from_attributes": True}

# Resumes
class ApplicationResumeCreate(BaseModel):
    file_name: Optional[str] = None
    content_text: Optional[str] = None
    uploaded_at: Optional[datetime] = None

class ApplicationResumeRead(BaseModel):
    id: int
    application_id: int
    file_name: Optional[str] = None
    content_text: Optional[str] = None
    uploaded_at: Optional[datetime] = None
    model_config = {"from_attributes": True}

# Stages
class ApplicationStageCreate(BaseModel):
    stage_name: str = Field(..., min_length=1)
    entered_at: Optional[datetime] = None
    exited_at: Optional[datetime] = None
    decision: Optional[str] = None

class ApplicationStageUpdate(BaseModel):
    exited_at: Optional[datetime] = None
    decision: Optional[str] = None

class ApplicationStageRead(BaseModel):
    application_id: int
    stage_name: str
    entered_at: datetime
    exited_at: Optional[datetime] = None
    decision: Optional[str] = None
    model_config = {"from_attributes": True}

# Candidate Rankings
class CandidateRankingBase(BaseModel):
    job_id: int
    candidate_name: str
    candidate_email: Optional[str] = None
    ranking_score: float
    ranked_date: Optional[date] = None

class CandidateRankingCreate(CandidateRankingBase):
    pass

class CandidateRankingUpdate(BaseModel):
    candidate_email: Optional[str] = None
    ranking_score: Optional[float] = None
    ranked_date: Optional[date] = None

class CandidateRankingRead(CandidateRankingBase):
    candidate_ranking_id: int
    model_config = {"from_attributes": True}
