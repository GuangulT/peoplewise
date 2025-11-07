from fastapi import APIRouter, Depends, HTTPException, status, Query, Path
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import date

from src.db.database import get_db
from src.schemas.payroll import PayrollRunCreate, PayrollRunRead, PayslipRead, BonusCreate, BonusRead, CompensationReviewCreate, CompensationReviewRead
from src.schemas.base import SuccessResponse
from src.schemas.common import PaginatedResponse, PaginatedResponseData
from src.services.payroll_service import PayrollService, get_payroll_service
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser  # For type hinting current_user
from src.core.pagination import PaginationParams, get_pagination_params

router = APIRouter()


@router.post(
    "/process",
    response_model=SuccessResponse[PayrollRunRead],
    status_code=status.HTTP_202_ACCEPTED,  # 202 Accepted for async task initiation
    summary="Initiate Payroll Processing Run",
    description="Initiates a payroll processing run for a given month and year. Can be filtered by departments or specific employees. A dry run can also be performed.",
)
async def initiate_payroll_run_endpoint(
    run_data: PayrollRunCreate,
    db: AsyncSession = Depends(get_db),
    service: PayrollService = Depends(get_payroll_service),
    current_user: FastAPIUser = Depends(get_current_active_user),  # Protected
):
    # TODO: Role-based access control (e.g., HR Admin, Payroll Specialist)
    # if current_user.role not in ["admin", "payroll_specialist"]:
    #     raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to initiate payroll runs.")

    try:
        payroll_run = await service.initiate_payroll_run(
            db=db, run_data=run_data, user_id=current_user.id
        )
    except ValueError as ve:  # Catch specific errors from service
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))

    if not payroll_run:  # Should be caught by specific exceptions generally
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to initiate payroll run.",
        )

    return SuccessResponse[PayrollRunRead](
        data=payroll_run,
        message="Payroll processing run initiated successfully. Check status for completion.",
    )


@router.get(
    "/runs/",
    response_model=PaginatedResponse[PayrollRunRead],
    summary="List Payroll Runs",
    description="Retrieves a list of all payroll runs.",
)
async def list_payroll_runs_endpoint(
    db: AsyncSession = Depends(get_db),
    service: PayrollService = Depends(get_payroll_service),
    pagination: PaginationParams = Depends(get_pagination_params),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    """List all payroll runs"""
    try:
        # This method needs to be implemented in the service
        runs, pagination_info = await service.list_payroll_runs(db=db, pagination=pagination)
        return PaginatedResponse[PayrollRunRead](
            data=PaginatedResponseData(items=runs, pagination=pagination_info)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving payroll runs: {str(e)}"
        )


@router.get(
    "/runs/{run_id}",
    response_model=SuccessResponse[PayrollRunRead],
    summary="Get Payroll Run Status/Details",
    description="Retrieves the details and status of a specific payroll processing run.",
)
async def get_payroll_run_status_endpoint(
    run_id: int = Path(..., description="ID of the payroll run"),
    db: AsyncSession = Depends(get_db),
    service: PayrollService = Depends(get_payroll_service),
    current_user: FastAPIUser = Depends(get_current_active_user),  # Protected
):
    # TODO: Role-based access
    payroll_run = await service.get_payroll_run_status(db=db, payroll_run_id=run_id)
    if not payroll_run:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Payroll run with ID {run_id} not found.",
        )
    return SuccessResponse[PayrollRunRead](data=payroll_run)


@router.get(
    "/payslips/{employee_id}/",
    response_model=PaginatedResponse[PayslipRead],
    summary="Get Employee Payslips",
    description="Retrieves a paginated list of payslips for a specific employee, optionally filtered by month and year.",
)
async def get_employee_payslips_endpoint(
    employee_id: int = Path(..., description="ID of the employee"),
    month: Optional[int] = Query(
        None, ge=1, le=12, description="Filter payslips by month"
    ),
    year: Optional[int] = Query(None, ge=2000, description="Filter payslips by year"),
    db: AsyncSession = Depends(get_db),
    service: PayrollService = Depends(get_payroll_service),
    pagination: PaginationParams = Depends(get_pagination_params),
    current_user: FastAPIUser = Depends(get_current_active_user),  # Protected
):
    # TODO: Authorization:
    # - Can current_user view payslips for this employee_id? (Self, manager, HR/Payroll role)
    # if not (current_user.id == employee_id or current_user.role in ["admin", "payroll_specialist"]):
    #     # Add manager check if applicable
    #     raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view these payslips.")

    try:
        payslips, pagination_info = await service.get_employee_payslips(
            db=db, employee_id=employee_id, month=month, year=year, pagination=pagination
        )
        return PaginatedResponse[PayslipRead](
            data=PaginatedResponseData(items=payslips, pagination=pagination_info)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving employee payslips: {str(e)}"
        )


@router.get(
    "/payslips/{payslip_id}",
    response_model=SuccessResponse[PayslipRead],
    summary="Get Payslip Details",
    description="Retrieves the full details of a specific payslip by its ID.",
)
async def get_payslip_details_endpoint(
    payslip_id: int = Path(..., description="ID of the payslip"),
    db: AsyncSession = Depends(get_db),
    service: PayrollService = Depends(get_payroll_service),
    current_user: FastAPIUser = Depends(get_current_active_user),  # Protected
):
    # TODO: Authorization: Fetch payslip, then check if current_user can access based on payslip.employee_id
    try:
        payslip = await service.get_payslip_details(db=db, payslip_id=payslip_id)
        if not payslip:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail=f"Payslip with ID {payslip_id} not found.",
            )

        # Example authorization check after fetching:
        # if not (current_user.id == payslip.employee_id or current_user.role in ["admin", "payroll_specialist"]):
        #     raise HTTPException(status_code=status.HTTP_403_FORBIDDEN, detail="Not authorized to view this payslip.")

        return SuccessResponse[PayslipRead](data=payslip)
    except HTTPException:
        raise
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Error retrieving payslip details: {str(e)}"
        )


@router.post(
    "/bonuses",
    response_model=SuccessResponse[BonusRead],
    status_code=status.HTTP_201_CREATED,
    summary="Add Employee Bonus",
    description="Add a bonus for an employee",
)
async def add_bonus_endpoint(
    bonus_data: BonusCreate,
    db: AsyncSession = Depends(get_db),
    service: PayrollService = Depends(get_payroll_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    try:
        bonus = await service.add_bonus(db=db, bonus_data=bonus_data)
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    
    return SuccessResponse[BonusRead](
        data=bonus,
        message="Bonus added successfully."
    )


@router.post(
    "/compensation-reviews",
    response_model=SuccessResponse[CompensationReviewRead],
    status_code=status.HTTP_201_CREATED,
    summary="Create Compensation Review",
    description="Create a compensation review for an employee",
)
async def create_compensation_review_endpoint(
    review_data: CompensationReviewCreate,
    db: AsyncSession = Depends(get_db),
    service: PayrollService = Depends(get_payroll_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    try:
        review = await service.create_compensation_review(db=db, review_data=review_data)
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    
    return SuccessResponse[CompensationReviewRead](
        data=review,
        message="Compensation review created successfully."
    )


@router.post(
    "/compensation-reviews/{review_id}/approve",
    response_model=SuccessResponse[Dict[str, Any]],
    summary="Approve Salary Change",
    description="Approve salary change from compensation review",
)
async def approve_salary_change_endpoint(
    review_id: int = Path(..., description="ID of the compensation review"),
    employee_id: int = Query(..., description="Employee ID for verification"),
    db: AsyncSession = Depends(get_db),
    service: PayrollService = Depends(get_payroll_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    try:
        salary = await service.approve_salary_change(db=db, review_id=review_id, employee_id=employee_id)
    except ValueError as ve:
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail=str(ve))
    
    return SuccessResponse[Dict[str, Any]](
        data={"message": "Salary change approved successfully"},
        message="Salary change approved."
    )


@router.get(
    "/runs/{run_id}/totals",
    response_model=SuccessResponse[Dict[str, Any]],
    summary="Get Payroll Run Totals",
    description="Calculate totals for a specific payroll run",
)
async def get_payroll_totals_endpoint(
    run_id: int = Path(..., description="ID of the payroll run"),
    db: AsyncSession = Depends(get_db),
    service: PayrollService = Depends(get_payroll_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    totals = await service.calculate_payroll_totals(db=db, payroll_run_id=run_id)
    return SuccessResponse[Dict[str, Any]](data=totals)


@router.get(
    "/summary",
    response_model=SuccessResponse[Dict[str, Any]],
    summary="Get Payroll Summary",
    description="Get payroll summary report for a date range",
)
async def get_payroll_summary_endpoint(
    start_date: date = Query(..., description="Start date for the summary"),
    end_date: date = Query(..., description="End date for the summary"),
    db: AsyncSession = Depends(get_db),
    service: PayrollService = Depends(get_payroll_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    summary = await service.get_payroll_summary(db=db, start_date=start_date, end_date=end_date)
    return SuccessResponse[Dict[str, Any]](data=summary)
