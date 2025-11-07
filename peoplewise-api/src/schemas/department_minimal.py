from __future__ import annotations
from pydantic import BaseModel, Field
from pydantic import AliasChoices

class DepartmentReadMinimal(BaseModel):
    department_id: int
    # Accept either dept_name (DB/ORM) or legacy name (old code) to be safe
    dept_name: str = Field(..., validation_alias=AliasChoices("dept_name", "name"))

    model_config = {
        "from_attributes": True,
        "populate_by_name": True,
    }
