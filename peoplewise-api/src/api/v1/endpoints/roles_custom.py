from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, and_
from typing import List

from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser
from src.models.user import Role
from src.db.database import get_db
from src.schemas.user import RoleCreate, RoleResponse, RoleUpdate

router = APIRouter()

@router.get("/", response_model=List[RoleResponse])
async def list_roles(
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user)
):
    """List all roles"""
    try:
        result = await db.execute(select(Role))
        roles = result.scalars().all()
        return roles
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve roles: {str(e)}"
        )
@router.post("/", response_model=RoleResponse, status_code=status.HTTP_201_CREATED)
async def create_role(
    role_data: RoleCreate,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    """
    Create a new role.

    - Validates that the role name is unique.
    - Commits to the database and returns the created role.
    """
    from sqlalchemy.exc import IntegrityError

    try:
        # Check if role name already exists
        result = await db.execute(select(Role).where(Role.role_name == role_data.role_name))
        existing_role = result.scalar_one_or_none()

        if existing_role:
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Role name '{role_data.role_name}' already exists.",
            )

        # Create the new role
        new_role = Role(
            role_name=role_data.role_name,
            description=role_data.description,
        )

        db.add(new_role)

        try:
            await db.commit()
        except IntegrityError:
            await db.rollback()
            raise HTTPException(
                status_code=status.HTTP_400_BAD_REQUEST,
                detail=f"Role name '{role_data.role_name}' already exists.",
            )

        # Refresh to load auto-generated fields (e.g., role_id)
        await db.refresh(new_role)
        return new_role

    except HTTPException:
        # Pass through known HTTP exceptions without altering
        raise
    except Exception as e:
        # Rollback on unknown DB/logic errors
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create role: {str(e)}",
        )

@router.get("/{role_id}", response_model=RoleResponse)
async def get_role(
    role_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user)
):
    """Get role by ID"""
    try:
        result = await db.execute(select(Role).where(Role.role_id == role_id))
        role = result.scalar_one_or_none()
        if not role:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Role not found"
            )
        return role
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to retrieve role: {str(e)}"
        )

@router.patch("/{role_id}", response_model=RoleResponse)
async def update_role(
    role_id: int,
    role_update: RoleUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user)
):
    """Update role"""
    try:
        result = await db.execute(select(Role).where(Role.role_id == role_id))
        role = result.scalar_one_or_none()
        if not role:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Role not found"
            )
        
        # Update only provided fields
        if role_update.role_name is not None:
            # Check if new role name already exists
            result = await db.execute(
                select(Role).where(
                    Role.role_name == role_update.role_name,
                    Role.role_id != role_id
                )
            )
            existing_role = result.scalar_one_or_none()
            if existing_role:
                raise HTTPException(
                    status_code=status.HTTP_400_BAD_REQUEST,
                    detail="Role name already exists"
                )
            role.role_name = role_update.role_name
        
        if role_update.description is not None:
            role.description = role_update.description
        
        await db.commit()
        await db.refresh(role)
        return role
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to update role: {str(e)}"
        )

@router.delete("/{role_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_role(
    role_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user)
):
    """Delete role"""
    try:
        result = await db.execute(select(Role).where(Role.role_id == role_id))
        role = result.scalar_one_or_none()
        if not role:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Role not found"
            )
        
        await db.delete(role)
        await db.commit()
    except HTTPException:
        raise
    except Exception as e:
        await db.rollback()
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to delete role: {str(e)}"
        )