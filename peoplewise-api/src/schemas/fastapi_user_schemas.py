import uuid
from typing import Optional
from fastapi_users import schemas
from pydantic import EmailStr

class UserRead(schemas.BaseUser[uuid.UUID]):
    role_id: Optional[int] = None
    employee_id: Optional[int] = None
    phone: Optional[str] = None
    department_id: Optional[int] = None

class UserCreate(schemas.BaseUserCreate):
    role_id: Optional[int] = None
    employee_id: Optional[int] = None
    phone: Optional[str] = None
    department_id: Optional[int] = None

class UserUpdate(schemas.BaseUserUpdate):
    role_id: Optional[int] = None
    employee_id: Optional[int] = None
    phone: Optional[str] = None
    department_id: Optional[int] = None