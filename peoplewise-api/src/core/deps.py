from fastapi import Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from src.auth.fastapi_users_setup import current_active_user, current_superuser
from src.models.fastapi_user import FastAPIUser
from src.db.database import get_db

# Main authentication dependency - use FastAPI Users
async def get_current_active_user(
    current_user: FastAPIUser = Depends(current_active_user),
) -> FastAPIUser:
    return current_user

# Superuser dependency
async def get_current_superuser(
    current_user: FastAPIUser = Depends(current_superuser),
) -> FastAPIUser:
    return current_user

# Role-based access control dependency using FastAPI User's role_id
def has_role(required_role_ids: list[int]):
    async def role_checker(
        current_user: FastAPIUser = Depends(current_active_user),
        db: AsyncSession = Depends(get_db)
    ) -> FastAPIUser:
        if not current_user.role_id or current_user.role_id not in required_role_ids:
            raise HTTPException(
                status_code=status.HTTP_403_FORBIDDEN,
                detail="Not enough permissions"
            )
        return current_user
    return role_checker

# Convenience dependencies for common roles (assuming role IDs: 1=Admin, 2=HR, 3=Employee, etc.)
def get_admin_user(current_user: FastAPIUser = Depends(has_role([1]))) -> FastAPIUser:
    return current_user

def get_hr_user(current_user: FastAPIUser = Depends(has_role([1, 2]))) -> FastAPIUser:
    return current_user

def get_manager_user(current_user: FastAPIUser = Depends(has_role([1, 2, 4]))) -> FastAPIUser:
    return current_user

# Legacy compatibility - for endpoints that still expect the old User type
# These should be gradually replaced with the new FastAPI User dependencies
async def get_current_user(
    current_user: FastAPIUser = Depends(current_active_user),
) -> FastAPIUser:
    """Legacy alias for get_current_active_user"""
    return current_user