from pydantic import BaseModel, Field
from typing import Optional, List
from datetime import date, datetime
from decimal import Decimal  # For precise currency values

# Assuming PayFrequencyEnum is defined in models.payroll or a shared enum location
from src.models.payroll import PayFrequencyEnum, PayrollRunStatusEnum  # Importing from model for consistency


# --- SalaryAllowance Schemas ---
class SalaryAllowanceBase(BaseModel):
    allowance_type: str = Field(
        ..., description="Type of allowance (e.g., housing, transport)"
    )
    amount: Decimal = Field(..., gt=0, description="Amount of the allowance")
    description: Optional[str] = None


class SalaryAllowanceCreate(SalaryAllowanceBase):
    pass


class SalaryAllowanceRead(SalaryAllowanceBase):
    id: int
    # created_at: datetime # Optional, if needed from TimestampMixin
    # updated_at: datetime # Optional

    model_config = {"from_attributes": True}


# --- SalaryDeduction Schemas ---
class SalaryDeductionBase(BaseModel):
    deduction_type: str = Field(
        ..., description="Type of deduction (e.g., tax, insurance)"
    )
    amount: Decimal = Field(
        ..., gt=0, description="Amount or percentage for the deduction"
    )
    is_percentage: bool = Field(
        False, description="Is the amount a percentage of base salary?"
    )
    description: Optional[str] = None


class SalaryDeductionCreate(SalaryDeductionBase):
    pass


class SalaryDeductionRead(SalaryDeductionBase):
    id: int
    # created_at: datetime # Optional
    # updated_at: datetime # Optional

    model_config = {"from_attributes": True}


# --- Salary Schemas ---
class SalaryBase(BaseModel):
    employee_id: int  # Usually set from path param or context, but good to have in base if creating directly
    base_salary: Decimal = Field(..., gt=0, description="Employee's base salary")
    currency: str = Field(
        "USD", min_length=3, max_length=3, description="ISO currency code (e.g., USD)"
    )
    pay_frequency: PayFrequencyEnum
    effective_date: date = Field(
        ..., description="Date from which this salary is effective"
    )


class SalaryCreate(SalaryBase):
    allowances: List[SalaryAllowanceCreate] = []
    deductions: List[SalaryDeductionCreate] = []
    # is_current will be handled by service logic (set previous to False)


class SalaryUpdate(BaseModel):  # For updating a specific salary record
    base_salary: Optional[Decimal] = Field(None, gt=0)
    currency: Optional[str] = Field(None, min_length=3, max_length=3)
    pay_frequency: Optional[PayFrequencyEnum] = None
    effective_date: Optional[date] = None
    is_current: Optional[bool] = (
        None  # Allow explicitly setting current status, though service usually manages this
    )

    # For allowances/deductions, PATCH often means full replacement of the list,
    # or more complex logic for partial updates (add/remove/update items).
    # For simplicity here, let's assume if provided, they replace existing ones for that salary_id.
    allowances: Optional[List[SalaryAllowanceCreate]] = None
    deductions: Optional[List[SalaryDeductionCreate]] = None


class SalaryRead(SalaryBase):
    id: int
    is_current: bool
    allowances: List[SalaryAllowanceRead] = []
    deductions: List[SalaryDeductionRead] = []
    net_salary: Optional[Decimal] = Field(
        None, description="Calculated net salary (base + allowances - deductions)"
    )

    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "examples": [
                {
                    "id": 1,
                    "employee_id": 1,
                    "base_salary": Decimal("60000.00"),  # Use Decimal for examples too
                    "currency": "USD",
                    "pay_frequency": "monthly",
                    "effective_date": "2024-01-01",
                    "is_current": True,
                    "allowances": [
                        {
                            "id": 1,
                            "allowance_type": "housing",
                            "amount": Decimal("1000.00"),
                            "description": "Monthly housing allowance",
                        },
                        {
                            "id": 2,
                            "allowance_type": "transport",
                            "amount": Decimal("200.00"),
                            "description": None,
                        },
                    ],
                    "deductions": [
                        {
                            "id": 1,
                            "deduction_type": "tax",
                            "amount": Decimal("1000.00"),
                            "is_percentage": False,
                            "description": "Monthly income tax estimate",
                        },  # Changed example to be monthly
                        {
                            "id": 2,
                            "deduction_type": "insurance",
                            "amount": Decimal("100.00"),
                            "is_percentage": False,
                            "description": "Health insurance premium",
                        },
                    ],
                    "net_salary": Decimal(
                        "59100.00"
                    ),  # 60000 + 1000 + 200 - 1000 - 100
                    "created_at": "2024-01-01T08:00:00Z",
                    "updated_at": "2024-01-01T08:00:00Z",
                }
            ]
        },
        "arbitrary_types_allowed": True,  # To allow Decimal in examples directly without Pydantic serializing them to str for the example dict itself
    }


# --- PayrollRun Schemas ---
class PayrollRunBase(BaseModel):
    pay_period_start: date
    pay_period_end: date
    pay_date: date


class PayrollRunCreate(BaseModel):
    month: int = Field(..., ge=1, le=12)
    year: int = Field(..., ge=2000)
    department_ids: List[int] = Field(
        [],
        description="List of department IDs to include in this run. Empty means all.",
    )
    employee_ids: List[int] = Field(
        [],
        description="List of specific employee IDs to include. Empty means all (respecting department filter).",
    )
    dry_run: bool = Field(
        False,
        description="If True, calculates payslips but does not save them or commit changes.",
    )


class PayrollRunRead(PayrollRunBase):
    payroll_run_id: int
    status: PayrollRunStatusEnum
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "examples": [
                {
                    "payroll_run_id": 1,
                    "pay_period_start": "2024-01-01",
                    "pay_period_end": "2024-01-31",
                    "pay_date": "2024-01-31",
                    "status": "completed",
                    "created_at": "2024-01-25T08:00:00Z",
                    "updated_at": "2024-01-25T11:30:00Z",
                }
            ]
        },
        "arbitrary_types_allowed": True,
    }


# --- Payslip Schemas ---
class PayslipAllowanceEntryRead(BaseModel):
    entry_id: int
    allowance_name: str
    amount: Decimal
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PayslipDeductionEntryRead(BaseModel):
    entry_id: int
    deduction_name: str
    amount: Decimal
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


class PayslipBase(BaseModel):
    employee_id: int
    payroll_run_id: int
    gross_pay: Decimal
    total_allowances: Decimal
    total_deductions: Decimal
    net_pay: Decimal


class PayslipRead(PayslipBase):
    payslip_id: int
    allowance_entries: List[PayslipAllowanceEntryRead] = []
    deduction_entries: List[PayslipDeductionEntryRead] = []
    created_at: datetime
    updated_at: datetime

    model_config = {
        "from_attributes": True,
        "json_schema_extra": {
            "examples": [
                {
                    "payslip_id": 101,
                    "payroll_run_id": 1,
                    "employee_id": 1,
                    "gross_pay": Decimal("5500.00"),
                    "total_allowances": Decimal("500.00"),
                    "total_deductions": Decimal("1000.00"),
                    "net_pay": Decimal("4500.00"),
                    "allowance_entries": [
                        {"entry_id": 1, "allowance_name": "Bonus", "amount": Decimal("500.00"), "created_at": "2024-01-25T10:00:00Z", "updated_at": "2024-01-25T10:00:00Z"}
                    ],
                    "deduction_entries": [
                        {"entry_id": 1, "deduction_name": "Tax", "amount": Decimal("800.00"), "created_at": "2024-01-25T10:00:00Z", "updated_at": "2024-01-25T10:00:00Z"},
                        {"entry_id": 2, "deduction_name": "Insurance", "amount": Decimal("200.00"), "created_at": "2024-01-25T10:00:00Z", "updated_at": "2024-01-25T10:00:00Z"},
                    ],
                    "created_at": "2024-01-25T10:00:00Z",
                    "updated_at": "2024-01-25T10:00:00Z",
                }
            ]
        },
        "arbitrary_types_allowed": True,
    }


# --- CompensationReview Schemas ---
class CompensationReviewBase(BaseModel):
    employee_id: int
    manager_id: int
    review_date: date
    raise_amount: Optional[Decimal] = Field(None, ge=0, description="Raise amount in base currency")
    bonus_amount: Optional[Decimal] = Field(None, ge=0, description="Bonus amount in base currency")
    comments: Optional[str] = Field(None, description="Review comments")


class CompensationReviewCreate(CompensationReviewBase):
    pass


class CompensationReviewUpdate(BaseModel):
    manager_id: Optional[int] = None
    review_date: Optional[date] = None
    raise_amount: Optional[Decimal] = Field(None, ge=0)
    bonus_amount: Optional[Decimal] = Field(None, ge=0)
    comments: Optional[str] = None


class CompensationReviewRead(CompensationReviewBase):
    review_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}


# --- Bonus Schemas ---
class BonusBase(BaseModel):
    employee_id: int
    bonus_amount: Decimal = Field(..., gt=0, description="Bonus amount")
    bonus_date: date
    bonus_type: Optional[str] = Field(None, description="Type of bonus (e.g., performance, retention)")
    description: Optional[str] = Field(None, description="Bonus description")


class BonusCreate(BonusBase):
    pass


class BonusUpdate(BaseModel):
    bonus_amount: Optional[Decimal] = Field(None, gt=0)
    bonus_date: Optional[date] = None
    bonus_type: Optional[str] = None
    description: Optional[str] = None


class BonusRead(BonusBase):
    bonus_id: int
    created_at: datetime
    updated_at: datetime

    model_config = {"from_attributes": True}
