from fastapi import APIRouter, Depends, Path, Query, status, HTTPException
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional

from src.db.database import get_db
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser
from src.schemas.certification import CertificationCreate, CertificationUpdate, CertificationRead
from src.schemas.common import PaginatedResponse, PaginatedResponseData
from src.schemas.base import SuccessResponse
from src.core.pagination import PaginationParams, get_pagination_params
from src.services.certification_service import CertificationService, get_certification_service

router = APIRouter()

@router.post("/", response_model=SuccessResponse[CertificationRead], status_code=status.HTTP_201_CREATED)
async def create_cert(
    payload: CertificationCreate,
    db: AsyncSession = Depends(get_db),
    service: CertificationService = Depends(get_certification_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    created = await service.create(db, payload)
    return SuccessResponse(data=created, message="Certification created.")

@router.get("/", response_model=PaginatedResponse[CertificationRead])
async def list_certs(
    employee_id: Optional[int] = Query(None),
    pagination: PaginationParams = Depends(get_pagination_params),
    db: AsyncSession = Depends(get_db),
    service: CertificationService = Depends(get_certification_service),
):
    items, page_info = await service.list(db, pagination, employee_id)
    return PaginatedResponse(data=PaginatedResponseData(items=items, pagination=page_info))

@router.get("/{cert_id}", response_model=SuccessResponse[CertificationRead])
async def get_cert(
    cert_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    service: CertificationService = Depends(get_certification_service),
):
    obj = await service.get(db, cert_id)
    if not obj:
        raise HTTPException(status_code=404, detail="Certification not found.")
    return SuccessResponse(data=obj)

@router.patch("/{cert_id}", response_model=SuccessResponse[CertificationRead])
async def update_cert(
    payload: CertificationUpdate,
    cert_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    service: CertificationService = Depends(get_certification_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    updated = await service.update(db, cert_id, payload)
    if not updated:
        raise HTTPException(status_code=404, detail="Certification not found.")
    return SuccessResponse(data=updated, message="Certification updated.")

@router.delete("/{cert_id}", response_model=SuccessResponse[None])
async def delete_cert(
    cert_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    service: CertificationService = Depends(get_certification_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    ok = await service.delete(db, cert_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Certification not found.")
    return SuccessResponse(message="Certification deleted.")
