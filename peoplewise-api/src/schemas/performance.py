from __future__ import annotations

from pydantic import BaseModel, Field, field_validator
from typing import Optional, List
from datetime import date, datetime
from decimal import Decimal


class ObjectiveBase(BaseModel):
    objective_text: str = Field(..., description="The objective description")
    due_date: Optional[date] = Field(None, description="Due date for the objective")


class ObjectiveCreate(ObjectiveBase):
    employee_id: int = Field(..., description="ID of the employee this objective is for")
    manager_id: int = Field(..., description="ID of the manager setting this objective")


class ObjectiveUpdate(BaseModel):
    objective_text: Optional[str] = Field(None, description="Updated objective description")
    due_date: Optional[date] = Field(None, description="Updated due date")


class ObjectiveResponse(ObjectiveBase):
    objective_id: int
    employee_id: int
    manager_id: int
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    # Include related data
    employee_name: Optional[str] = None
    manager_name: Optional[str] = None
    
    # Include latest assessment and review if available
    latest_self_assessment: Optional["SelfAssessmentMinimal"] = None
    latest_manager_review: Optional["ManagerReviewMinimal"] = None

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "examples": [
                {
                    "objective_id": 1,
                    "employee_id": 123,
                    "manager_id": 456,
                    "objective_text": "Complete advanced Python certification",
                    "due_date": "2024-06-30",
                    "created_at": "2024-01-15T10:00:00Z",
                    "updated_at": "2024-01-20T14:30:00Z",
                    "employee_name": "John Doe",
                    "manager_name": "Jane Smith"
                }
            ]
        }
    }


class SelfAssessmentBase(BaseModel):
    self_rating: Optional[int] = Field(None, ge=1, le=5, description="Self rating from 1-5")
    comments: Optional[str] = Field(None, description="Self assessment comments")


class SelfAssessmentCreate(SelfAssessmentBase):
    objective_id: int = Field(..., description="ID of the objective being assessed")
    submission_date: date = Field(..., description="Date of submission")


class SelfAssessmentUpdate(BaseModel):
    self_rating: Optional[int] = Field(None, ge=1, le=5, description="Updated self rating")
    comments: Optional[str] = Field(None, description="Updated comments")


class SelfAssessmentResponse(SelfAssessmentBase):
    self_assessment_id: int
    objective_id: int
    submission_date: date
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    # Include objective details
    objective: Optional[ObjectiveMinimal] = None

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "examples": [
                {
                    "self_assessment_id": 1,
                    "objective_id": 1,
                    "self_rating": 4,
                    "comments": "Made good progress on certification modules",
                    "submission_date": "2024-03-15",
                    "created_at": "2024-03-15T09:00:00Z"
                }
            ]
        }
    }


class ManagerReviewBase(BaseModel):
    manager_rating: Optional[int] = Field(None, ge=1, le=5, description="Manager rating from 1-5")
    comments: Optional[str] = Field(None, description="Manager review comments")


class ManagerReviewCreate(ManagerReviewBase):
    objective_id: int = Field(..., description="ID of the objective being reviewed")
    manager_id: int = Field(..., description="ID of the manager conducting review")
    review_date: date = Field(..., description="Date of review")


class ManagerReviewUpdate(BaseModel):
    manager_rating: Optional[int] = Field(None, ge=1, le=5, description="Updated manager rating")
    comments: Optional[str] = Field(None, description="Updated comments")


class ManagerReviewResponse(ManagerReviewBase):
    manager_review_id: int
    objective_id: int
    manager_id: int
    review_date: date
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    # Include related data
    manager_name: Optional[str] = None
    objective: Optional[ObjectiveMinimal] = None

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "examples": [
                {
                    "manager_review_id": 1,
                    "objective_id": 1,
                    "manager_id": 456,
                    "manager_rating": 4,
                    "comments": "Good progress, on track to complete by deadline",
                    "review_date": "2024-03-20",
                    "created_at": "2024-03-20T15:00:00Z",
                    "manager_name": "Jane Smith"
                }
            ]
        }
    }


class PerformanceScoreResponse(BaseModel):
    performance_score_id: int
    employee_id: int
    review_year: int
    score: float = Field(..., description="Performance score")
    created_at: datetime
    updated_at: Optional[datetime] = None
    
    # Include calculation details
    total_objectives: int = 0
    completed_objectives: int = 0
    average_self_rating: Optional[float] = None
    average_manager_rating: Optional[float] = None

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "examples": [
                {
                    "performance_score_id": 1,
                    "employee_id": 123,
                    "review_year": 2024,
                    "score": 4.2,
                    "total_objectives": 5,
                    "completed_objectives": 4,
                    "average_self_rating": 4.0,
                    "average_manager_rating": 4.3,
                    "created_at": "2024-12-31T23:59:59Z"
                }
            ]
        }
    }


# Minimal schemas for nested relationships
class ObjectiveMinimal(BaseModel):
    objective_id: int
    objective_text: str
    due_date: Optional[date] = None

    model_config = {"from_attributes": True}


class SelfAssessmentMinimal(BaseModel):
    self_assessment_id: int
    self_rating: Optional[int] = None
    submission_date: date

    model_config = {"from_attributes": True}


class ManagerReviewMinimal(BaseModel):
    manager_review_id: int
    manager_rating: Optional[int] = None
    review_date: date

    model_config = {"from_attributes": True}


# List response schemas
class ObjectiveListResponse(BaseModel):
    objectives: List[ObjectiveResponse]
    total: int
    
    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "objectives": [
                        {
                            "objective_id": 1,
                            "employee_id": 123,
                            "manager_id": 456,
                            "objective_text": "Complete certification",
                            "due_date": "2024-06-30"
                        }
                    ],
                    "total": 1
                }
            ]
        }
    }


class SelfAssessmentListResponse(BaseModel):
    assessments: List[SelfAssessmentResponse]
    total: int


class PerformanceScoreListResponse(BaseModel):
    scores: List[PerformanceScoreResponse]
    total: int