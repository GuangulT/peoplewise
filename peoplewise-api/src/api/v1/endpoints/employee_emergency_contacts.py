from __future__ import annotations
from fastapi import APIRouter, Depends, Path, HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.database import get_db
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser
from src.schemas.base import SuccessResponse
from src.schemas.employee_experience import (
    EmergencyContactCreate, EmergencyContactUpdate, EmergencyContactRead
)
from src.services.employee_emergency_contact_service import (
    EmployeeEmergencyContactService, get_employee_emergency_contact_service
)

router = APIRouter()

@router.get(
    "/{employee_id}/emergency-contacts",
    response_model=SuccessResponse[list[EmergencyContactRead]],
    summary="List emergency contacts for an employee",
)
async def list_employee_contacts(
    employee_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: EmployeeEmergencyContactService = Depends(get_employee_emergency_contact_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    items = await svc.list_by_employee(db, employee_id)
    return SuccessResponse(data=items)

@router.post(
    "/{employee_id}/emergency-contacts",
    status_code=status.HTTP_201_CREATED,
    response_model=SuccessResponse[EmergencyContactRead],
    summary="Create emergency contact",
)
async def create_employee_contact(
    payload: EmergencyContactCreate,
    employee_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: EmployeeEmergencyContactService = Depends(get_employee_emergency_contact_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    created = await svc.create(db, employee_id, payload)
    return SuccessResponse(data=created, message="Emergency contact created.")

@router.get(
    "/{employee_id}/emergency-contacts/{contact_id}",
    response_model=SuccessResponse[EmergencyContactRead],
    summary="Get emergency contact",
)
async def get_employee_contact(
    employee_id: int = Path(...),
    contact_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: EmployeeEmergencyContactService = Depends(get_employee_emergency_contact_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    item = await svc.get(db, employee_id, contact_id)
    if not item:
        raise HTTPException(status_code=404, detail="Contact not found")
    return SuccessResponse(data=item)

@router.patch(
    "/{employee_id}/emergency-contacts/{contact_id}",
    response_model=SuccessResponse[EmergencyContactRead],
    summary="Update emergency contact",
)
async def update_employee_contact(
    payload: EmergencyContactUpdate,
    employee_id: int = Path(...),
    contact_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: EmployeeEmergencyContactService = Depends(get_employee_emergency_contact_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    updated = await svc.update(db, employee_id, contact_id, payload)
    if not updated:
        raise HTTPException(status_code=404, detail="Contact not found")
    return SuccessResponse(data=updated, message="Emergency contact updated.")

@router.delete(
    "/{employee_id}/emergency-contacts/{contact_id}",
    response_model=SuccessResponse[None],
    summary="Delete emergency contact",
)
async def delete_employee_contact(
    employee_id: int = Path(...),
    contact_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: EmployeeEmergencyContactService = Depends(get_employee_emergency_contact_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    ok = await svc.delete(db, employee_id, contact_id)
    if not ok:
        raise HTTPException(status_code=404, detail="Contact not found")
    return SuccessResponse(message="Emergency contact deleted.")

@router.post(
    "/{employee_id}/emergency-contacts/{contact_id}/make-primary",
    response_model=SuccessResponse[EmergencyContactRead],
    summary="Set contact as primary",
)
async def set_primary_employee_contact(
    employee_id: int = Path(...),
    contact_id: int = Path(...),
    db: AsyncSession = Depends(get_db),
    svc: EmployeeEmergencyContactService = Depends(get_employee_emergency_contact_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    item = await svc.set_primary(db, employee_id, contact_id)
    if not item:
        raise HTTPException(status_code=404, detail="Contact not found")
    return SuccessResponse(data=item, message="Primary contact updated.")
