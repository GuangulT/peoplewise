from __future__ import annotations

from datetime import date
from typing import Optional, List

from pydantic import BaseModel


class BenefitEnrollmentRead(BaseModel):
    employee_id: int
    plan_id: int
    plan_name: Optional[str]
    category: Optional[str]
    start_date: date
    end_date: Optional[date]

    class Config:
        from_attributes = True


class BenefitEnrollmentList(BaseModel):
    items: List[BenefitEnrollmentRead]
