from fastapi import APIRouter, Depends, Path, Query, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from src.db.database import get_db
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser
from src.schemas.work_auth import WorkAuthCreate, WorkAuthUpdate, WorkAuthRead
from src.schemas.common import PaginatedResponse, PaginatedResponseData
from src.schemas.base import SuccessResponse
from src.core.pagination import PaginationParams, get_pagination_params
from src.services.work_auth_service import WorkAuthService, get_work_auth_service

router = APIRouter()

@router.post("/", response_model=SuccessResponse[WorkAuthRead], status_code=status.HTTP_201_CREATED)
async def create_work_auth(
    payload: WorkAuthCreate,
    db: AsyncSession = Depends(get_db),
    service: WorkAuthService = Depends(get_work_auth_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    created = await service.create(db, payload)
    return SuccessResponse(data=created, message="Work authorization created.")

@router.get("/", response_model=PaginatedResponse[WorkAuthRead])
async def list_work_auths(
    employee_id: Optional[int] = Query(None),
    pagination: PaginationParams = Depends(get_pagination_params),
    db: AsyncSession = Depends(get_db),
    service: WorkAuthService = Depends(get_work_auth_service),
):
    items, page_info = await service.list(db, pagination, employee_id)
    return PaginatedResponse(data=PaginatedResponseData(items=items, pagination=page_info))

@router.get("/{wa_id}", response_model=SuccessResponse[WorkAuthRead])
async def get_work_auth(
    wa_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    service: WorkAuthService = Depends(get_work_auth_service),
):
    obj = await service.get(db, wa_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Work authorization not found.")
    return SuccessResponse(data=obj)

@router.patch("/{wa_id}", response_model=SuccessResponse[WorkAuthRead])
async def update_work_auth(
    payload: WorkAuthUpdate,
    wa_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    service: WorkAuthService = Depends(get_work_auth_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    updated = await service.update(db, wa_id, payload)
    if not updated:
        raise HTTPException(status_code=404, detail="Work authorization not found.")
    return SuccessResponse(data=updated, message="Work authorization updated.")

@router.delete("/{wa_id}", response_model=SuccessResponse[None])
async def delete_work_auth(
    wa_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    service: WorkAuthService = Depends(get_work_auth_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    ok = await service.delete(db, wa_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Work authorization not found.")
    return SuccessResponse(message="Work authorization deleted.")
