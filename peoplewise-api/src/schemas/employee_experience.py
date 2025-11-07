from pydantic import BaseModel, Field, EmailStr
from typing import Optional, Literal
from datetime import date, datetime

RelationshipLiteral = Literal[
    "spouse", "partner", "parent", "sibling", "child", "relative", "friend", "other"
]
PreferredContactLiteral = Literal["phone", "email"]

class EmergencyContactBase(BaseModel):
    full_name: str = Field(..., max_length=200)
    # maps to model attribute "relation"
    relationship: RelationshipLiteral = Field(..., alias="relation")

    phone_primary: str = Field(..., max_length=40)
    phone_alt: Optional[str] = Field(None, max_length=40)
    email: Optional[EmailStr] = None

    address_line1: Optional[str] = Field(None, max_length=255)
    address_line2: Optional[str] = Field(None, max_length=255)
    city: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)
    country: Optional[str] = Field(None, min_length=2, max_length=2)

    preferred_contact: Optional[PreferredContactLiteral] = None
    is_primary: bool = False

    model_config = {
        "populate_by_name": True,   # allow using "relationship" in payloads
        "from_attributes": True,
    }

class EmergencyContactCreate(EmergencyContactBase):
    pass

class EmergencyContactUpdate(BaseModel):
    # allow partial updates; same alias mapping
    relationship: Optional[RelationshipLiteral] = Field(None, alias="relation")
    full_name: Optional[str] = Field(None, max_length=200)
    phone_primary: Optional[str] = Field(None, max_length=40)
    phone_alt: Optional[str] = Field(None, max_length=40)
    email: Optional[EmailStr] = None
    address_line1: Optional[str] = Field(None, max_length=255)
    address_line2: Optional[str] = Field(None, max_length=255)
    city: Optional[str] = Field(None, max_length=100)
    state: Optional[str] = Field(None, max_length=100)
    postal_code: Optional[str] = Field(None, max_length=20)
    country: Optional[str] = Field(None, min_length=2, max_length=2)
    preferred_contact: Optional[PreferredContactLiteral] = None
    is_primary: Optional[bool] = None

    model_config = {
        "populate_by_name": True,
        "from_attributes": True,
    }

class EmergencyContactRead(EmergencyContactBase):
    contact_id: int
    employee_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {
        "populate_by_name": True,
        "from_attributes": True,
    }
# --- Bank Accounts ------------------------------------------------------------


# keep in sync with your model’s allowed values
BankAccountType = Literal["checking", "savings"]

class BankAccountBase(BaseModel):
    account_type: BankAccountType = Field(..., description="checking|savings")
    bank_name: str = Field(..., max_length=150)
    account_number_last4: str = Field(..., min_length=4, max_length=4, description="masked last 4")
    routing_number: Optional[str] = Field(None, min_length=5, max_length=12)   # optional if using external tokens
    iban: Optional[str] = Field(None, max_length=34)
    swift_bic: Optional[str] = Field(None, max_length=11)
    is_primary: bool = False

    model_config = {
        "from_attributes": True,
        "populate_by_name": True,
    }

class BankAccountCreate(BankAccountBase):
    # if you store tokens instead of full numbers, include them here:
    token: Optional[str] = Field(None, description="Vault/payment token, not stored by us")

class BankAccountUpdate(BaseModel):
    account_type: Optional[BankAccountType] = None
    bank_name: Optional[str] = Field(None, max_length=150)
    account_number_last4: Optional[str] = Field(None, min_length=4, max_length=4)
    routing_number: Optional[str] = Field(None, min_length=5, max_length=12)
    iban: Optional[str] = Field(None, max_length=34)
    swift_bic: Optional[str] = Field(None, max_length=11)
    is_primary: Optional[bool] = None
    token: Optional[str] = None

    model_config = {
        "from_attributes": True,
        "populate_by_name": True,
    }

class BankAccountRead(BankAccountBase):
    bank_account_id: int
    employee_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True,
        "populate_by_name": True,
    }
