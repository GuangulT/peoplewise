# src/api/v1/endpoints/users.py
from uuid import UUID
from fastapi import APIRouter, Depends, HTTPException, status, Path
from sqlalchemy import select, outerjoin
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.database import get_db
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser as UserModel
from src.models.user import Role
from src.schemas.user import UserRead, UserPatchMe, UserPatch

router = APIRouter(prefix="/api/v1/users", tags=["Users V1"])

def _row_to_userread(row) -> UserRead:
    u: UserModel = row.UserModel
    return UserRead(
        id=str(u.id),
        email=u.email,
        is_active=u.is_active,
        is_superuser=u.is_superuser,
        is_verified=u.is_verified,
        role_id=u.role_id,
        employee_id=u.employee_id,
        phone=u.phone,
        department_id=u.department_id,
    )

@router.get("/me", response_model=UserRead, summary="Current User")
async def get_me(
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user),
):
    stmt = select(UserModel).where(UserModel.id == current_user.id)
    row = (await db.execute(stmt)).scalar_one_or_none()
    if not row:
        raise HTTPException(status_code=404, detail="User not found")
    return UserRead.model_validate(row)

@router.get("/{user_id}", response_model=UserRead, summary="User")
async def get_user_by_id(
    user_id: UUID = Path(..., description="User UUID"),
    db: AsyncSession = Depends(get_db),
    current_user = Depends(get_current_active_user),
):
    stmt = select(UserModel).where(UserModel.id == user_id)
    user = (await db.execute(stmt)).scalar_one_or_none()
    if not user:
        raise HTTPException(status_code=404, detail="The user does not exist.")
    return UserRead.model_validate(user)
