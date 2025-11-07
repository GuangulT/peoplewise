from typing import Optional, List
from pydantic import BaseModel, Field, constr

PlanName = constr(min_length=2, strip_whitespace=True)
Category = constr(min_length=2, strip_whitespace=True)

class BenefitPlanBase(BaseModel):
    plan_name: PlanName = Field(..., examples=["Health - PPO"])
    category: Category = Field(..., examples=["medical"])

class BenefitPlanCreate(BenefitPlanBase):
    pass

class BenefitPlanUpdate(BaseModel):
    plan_name: Optional[PlanName] = None
    category: Optional[Category] = None

class BenefitPlanRead(BenefitPlanBase):
    plan_id: int

    class Config:
        from_attributes = True  # Pydantic v2 (use orm_mode=True for v1)

class BenefitPlanList(BaseModel):
    total: int
    items: list[BenefitPlanRead]
