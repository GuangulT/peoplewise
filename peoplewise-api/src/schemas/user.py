# src/schemas/user.py
from __future__ import annotations
from pydantic import BaseModel, Field, EmailStr
from typing import Optional

# ------- Role Schemas -------
class RoleBase(BaseModel):
    role_name: str = Field(..., max_length=50)
    description: Optional[str] = None

class RoleCreate(RoleBase):
    pass

class RoleUpdate(BaseModel):
    role_name: Optional[str] = Field(None, max_length=50)
    description: Optional[str] = None

class RoleResponse(RoleBase):
    role_id: int
    model_config = {"from_attributes": True}

# ------- User Schemas (for /users endpoints) -------
class UserRead(BaseModel):
    id: str
    email: EmailStr
    is_active: bool
    is_superuser: bool
    is_verified: bool
    # app-specific extras (from your joined table/columns)
    role_id: Optional[int] = None
    employee_id: Optional[int] = None
    phone: Optional[str] = None
    department_id: Optional[int] = None

    model_config = {"from_attributes": True}

class UserPatchMe(BaseModel):
    # what a user can change about themselves
    phone: Optional[str] = None

class UserPatch(BaseModel):
    # what an admin can change about a user
    role_id: Optional[int] = None
    employee_id: Optional[int] = None
    phone: Optional[str] = None
    department_id: Optional[int] = None
