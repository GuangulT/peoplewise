from fastapi import APIRouter, Depends, Path, Query, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from src.db.database import get_db
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser
from src.schemas.asset import (
    AssetCreate, AssetUpdate, AssetRead,
    AssetAssignmentCreate, AssetAssignmentRead
)
from src.schemas.common import PaginatedResponse, PaginatedResponseData
from src.schemas.base import SuccessResponse
from src.core.pagination import PaginationParams, get_pagination_params
from src.services.asset_service import AssetService, get_asset_service

router = APIRouter()

# Assets
@router.post("/", response_model=SuccessResponse[AssetRead], status_code=status.HTTP_201_CREATED)
async def create_asset(
    payload: AssetCreate,
    db: AsyncSession = Depends(get_db),
    service: AssetService = Depends(get_asset_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    created = await service.create_asset(db, payload)
    return SuccessResponse(data=created, message="Asset created.")

@router.get("/", response_model=PaginatedResponse[AssetRead])
async def list_assets(
    q: Optional[str] = Query(None, description="Search in tag/type/model"),
    pagination: PaginationParams = Depends(get_pagination_params),
    db: AsyncSession = Depends(get_db),
    service: AssetService = Depends(get_asset_service),
):
    items, page_info = await service.list_assets(db, pagination, q)
    return PaginatedResponse(data=PaginatedResponseData(items=items, pagination=page_info))

@router.get("/{asset_id}", response_model=SuccessResponse[AssetRead])
async def get_asset(
    asset_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    service: AssetService = Depends(get_asset_service),
):
    obj = await service.get_asset(db, asset_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Asset not found.")
    return SuccessResponse(data=obj)

@router.patch("/{asset_id}", response_model=SuccessResponse[AssetRead])
async def update_asset(
    payload: AssetUpdate,
    asset_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    service: AssetService = Depends(get_asset_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    updated = await service.update_asset(db, asset_id, payload)
    if not updated:
        raise HTTPException(status_code=404, detail="Asset not found.")
    return SuccessResponse(data=updated, message="Asset updated.")

@router.delete("/{asset_id}", response_model=SuccessResponse[None])
async def delete_asset(
    asset_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    service: AssetService = Depends(get_asset_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    ok = await service.delete_asset(db, asset_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Asset not found.")
    return SuccessResponse(message="Asset deleted.")

# Assignments
@router.post("/assignments", response_model=SuccessResponse[AssetAssignmentRead], status_code=status.HTTP_201_CREATED)
async def assign_asset(
    payload: AssetAssignmentCreate,
    db: AsyncSession = Depends(get_db),
    service: AssetService = Depends(get_asset_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    created = await service.assign_asset(db, payload)
    return SuccessResponse(data=created, message="Asset assigned.")

@router.post("/assignments/{assignment_id}/return", response_model=SuccessResponse[AssetAssignmentRead])
async def return_asset(
    assignment_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    service: AssetService = Depends(get_asset_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    updated = await service.return_asset(db, assignment_id)
    if not updated:
        raise HTTPException(status_code=404, detail="Assignment not found.")
    return SuccessResponse(data=updated, message="Asset returned.")
