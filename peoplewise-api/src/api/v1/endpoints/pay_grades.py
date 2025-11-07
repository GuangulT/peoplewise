from fastapi import APIRouter, Depends, HTTPException, status, Query, Path
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional

from src.db.database import get_db
from src.schemas.pay_grade import PayGradeCreate, PayGradeResponse, PayGradeUpdate, PayGradeWithJobs
from src.schemas.base import SuccessResponse
from src.schemas.common import PaginatedResponse, PaginatedResponseData
from src.services.job_position_service import JobPositionService, get_job_position_service
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser
from src.core.pagination import PaginationParams, get_pagination_params
from src.core.sorting import SortingParams, get_sorting_params
from src.core.exceptions import NotFoundError, ConflictError

router = APIRouter()


@router.post(
    "/",
    response_model=SuccessResponse[PayGradeResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create Pay Grade",
    description="Creates a new pay grade with salary range.",
)
async def create_pay_grade(
    pay_grade_data: PayGradeCreate,
    db: AsyncSession = Depends(get_db),
    service: JobPositionService = Depends(get_job_position_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    """Create a new pay grade"""
    try:
        created_pay_grade = await service.create_pay_grade(
            db=db, pay_grade_data=pay_grade_data
        )
        return SuccessResponse[PayGradeResponse](
            data=created_pay_grade,
            message="Pay grade created successfully."
        )
    except ConflictError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail=f"Failed to create pay grade: {str(e)}"
        )


@router.get(
    "/{pay_grade_id}",
    response_model=SuccessResponse[PayGradeResponse],
    summary="Get Pay Grade",
    description="Retrieves details of a specific pay grade.",
)
async def get_pay_grade(
    pay_grade_id: int = Path(..., description="ID of the pay grade"),
    include_jobs: bool = Query(False, description="Include associated jobs in response"),
    db: AsyncSession = Depends(get_db),
    service: JobPositionService = Depends(get_job_position_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    """Get a pay grade by ID"""
    pay_grade = await service.get_pay_grade_by_id(
        db=db, pay_grade_id=pay_grade_id, include_jobs=include_jobs
    )
    if not pay_grade:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail="Pay grade not found."
        )
    return SuccessResponse[PayGradeResponse](data=pay_grade)


@router.get(
    "/",
    response_model=PaginatedResponse[PayGradeResponse],
    summary="List Pay Grades",
    description="Retrieves a list of pay grades with pagination and sorting.",
)
async def list_pay_grades(
    db: AsyncSession = Depends(get_db),
    service: JobPositionService = Depends(get_job_position_service),
    pagination: PaginationParams = Depends(get_pagination_params),
    sorting: SortingParams = Depends(get_sorting_params),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    """List pay grades with pagination and sorting"""
    pay_grades, pagination_info = await service.list_pay_grades(
        db=db,
        pagination=pagination,
        sorting=sorting
    )
    return PaginatedResponse[PayGradeResponse](
        data=PaginatedResponseData(items=pay_grades, pagination=pagination_info)
    )


@router.patch(
    "/{pay_grade_id}",
    response_model=SuccessResponse[PayGradeResponse],
    summary="Update Pay Grade",
    description="Updates specified fields for an existing pay grade.",
)
async def update_pay_grade(
    pay_grade_data: PayGradeUpdate,
    pay_grade_id: int = Path(..., description="ID of the pay grade to update"),
    db: AsyncSession = Depends(get_db),
    service: JobPositionService = Depends(get_job_position_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    """Update a pay grade"""
    try:
        updated_pay_grade = await service.update_pay_grade(
            db=db, pay_grade_id=pay_grade_id, pay_grade_data=pay_grade_data
        )
        if not updated_pay_grade:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Pay grade not found."
            )
        return SuccessResponse[PayGradeResponse](
            data=updated_pay_grade,
            message="Pay grade updated successfully."
        )
    except ConflictError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update pay grade."
        )


@router.delete(
    "/{pay_grade_id}",
    response_model=SuccessResponse[None],
    summary="Delete Pay Grade",
    description="Deletes a pay grade if no jobs are using it.",
)
async def delete_pay_grade(
    pay_grade_id: int = Path(..., description="ID of the pay grade to delete"),
    db: AsyncSession = Depends(get_db),
    service: JobPositionService = Depends(get_job_position_service),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    """Delete a pay grade"""
    try:
        success = await service.delete_pay_grade(db=db, pay_grade_id=pay_grade_id)
        if not success:
            raise HTTPException(
                status_code=status.HTTP_404_NOT_FOUND,
                detail="Pay grade not found."
            )
        return SuccessResponse[None](
            message="Pay grade deleted successfully."
        )
    except ConflictError as e:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to delete pay grade."
        )