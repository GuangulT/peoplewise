from pydantic import BaseModel, field_validator, Field, EmailStr, ValidationInfo
from typing import Optional, List, Any, Dict
from datetime import date

from src.schemas.base import SuccessResponse  # Assuming SuccessResponse is in base.py


class PaginationInfo(BaseModel):
    page: int = Field(..., gt=0, description="Current page number")
    limit: int = Field(..., gt=0, description="Items per page")
    total_items: int = Field(..., ge=0, description="Total number of items")
    total_pages: int = Field(..., ge=0, description="Total number of pages")
    has_next: bool = Field(..., description="True if there is a next page")
    has_prev: bool = Field(..., description="True if there is a previous page")

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "page": 1,
                    "limit": 20,
                    "total_items": 150,
                    "total_pages": 8,
                    "has_next": True,
                    "has_prev": False,
                }
            ]
        }
    }


class PaginatedResponseData(BaseModel):
    items: List[Any]
    pagination: PaginationInfo


class PaginatedResponse(SuccessResponse):
    data: PaginatedResponseData

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "success": True,
                    "data": {
                        "items": [
                            {"id": 1, "name": "Item 1"},
                            {"id": 2, "name": "Item 2"},
                        ],
                        "pagination": {
                            "page": 1,
                            "limit": 10,
                            "total_items": 2,
                            "total_pages": 1,
                            "has_next": False,
                            "has_prev": False,
                        },
                    },
                }
            ]
        }
    }


class Address(BaseModel):
    street: str
    city: str
    state: str
    zip: str = Field(..., alias="zip_code")  # Using alias if DB/model uses zip_code
    country: str = "USA"

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "street": "123 Main St",
                    "city": "New York",
                    "state": "NY",
                    "zip_code": "10001",
                    "country": "USA",
                }
            ]
        },
        "populate_by_name": True,  # Allows using alias in input and field name in output
    }


class EmergencyContact(BaseModel):
    name: str
    relationship: str
    phone: str
    email: Optional[EmailStr] = None

    model_config = {
        "json_schema_extra": {
            "examples": [
                {
                    "name": "Jane Doe",
                    "relationship": "Spouse",
                    "phone": "+1-555-123-4567",
                    "email": "jane.doe@example.com",
                }
            ]
        }
    }


class DateRange(BaseModel):
    start_date: date
    end_date: date

    @field_validator("end_date")
    @classmethod
    def end_date_after_start_date(cls, v: date, info: ValidationInfo) -> date:
        # Pydantic v2 uses ValidationInfo to access other field values
        if "start_date" in info.data and v < info.data["start_date"]:
            raise ValueError("end_date must be on or after start_date")
        return v

    model_config = {
        "json_schema_extra": {
            "examples": [{"start_date": "2024-01-01", "end_date": "2024-01-31"}]
        }
    }
