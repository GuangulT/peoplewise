from __future__ import annotations

from datetime import date, datetime
from enum import Enum as PyEnum
from typing import Optional

from pydantic import BaseModel, Field

from src.models.employee_address import AddressTypeEnum


class EmployeeAddressBase(BaseModel):
    type: AddressTypeEnum = AddressTypeEnum.home
    line1: str = Field(..., max_length=255)
    line2: Optional[str] = Field(None, max_length=255)
    city: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)
    country: Optional[str] = Field(None, max_length=2, description="ISO-3166 alpha-2, e.g., US")
    is_primary: bool = False
    valid_from: Optional[date] = None
    valid_to: Optional[date] = None


class EmployeeAddressCreate(EmployeeAddressBase):
    pass


class EmployeeAddressUpdate(BaseModel):
    type: Optional[AddressTypeEnum] = None
    line1: Optional[str] = Field(None, max_length=255)
    line2: Optional[str] = Field(None, max_length=255)
    city: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)
    country: Optional[str] = Field(None, max_length=2)
    is_primary: Optional[bool] = None
    valid_from: Optional[date] = None
    valid_to: Optional[date] = None


class EmployeeAddressRead(EmployeeAddressBase):
    address_id: int
    employee_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# minimal for embedding in other responses if needed
class EmployeeAddressMinimal(BaseModel):
    address_id: int
    type: AddressTypeEnum
    is_primary: bool
    city: Optional[str] = None
    state: Optional[str] = None
    country: Optional[str] = None

    model_config = {"from_attributes": True}
