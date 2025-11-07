from fastapi import APIRouter, Depends, HTTPException, status, Query
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional
from datetime import date

from src.db.database import get_db
from src.schemas.performance import (
    ObjectiveCreate, ObjectiveUpdate, ObjectiveResponse, ObjectiveListResponse,
    SelfAssessmentCreate, SelfAssessmentUpdate, SelfAssessmentResponse, SelfAssessmentListResponse,
    ManagerReviewCreate, ManagerReviewUpdate, ManagerReviewResponse,
    PerformanceScoreResponse, PerformanceScoreListResponse
)
from src.schemas.base import SuccessResponse, ErrorResponse
from src.services.performance_service import PerformanceService
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser
from src.core.exceptions import NotFoundError, ForbiddenError, ValidationError

router = APIRouter()


@router.post(
    "/objectives",
    response_model=SuccessResponse[ObjectiveResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Create Employee Objective",
    description="Create a new performance objective for an employee. Only managers can create objectives for their direct reports.",
)
async def create_objective(
    objective_data: ObjectiveCreate,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
    service: PerformanceService = Depends(PerformanceService),
):
    """Create a new objective for an employee."""
    try:
        objective = await service.create_objective(
            db=db,
            objective_data=objective_data,
            current_user_id=current_user.employee_id
        )
        
        # Convert to response schema with additional data
        response = ObjectiveResponse.model_validate(objective)
        
        # Add employee and manager names if needed
        if objective.employee:
            response.employee_name = f"{objective.employee.first_name} {objective.employee.last_name}"
        if objective.manager:
            response.manager_name = f"{objective.manager.first_name} {objective.manager.last_name}"
        
        return SuccessResponse[ObjectiveResponse](
            data=response,
            message="Objective created successfully"
        )
    except (NotFoundError, ForbiddenError, ValidationError) as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to create objective"
        )


@router.get(
    "/employees/{employee_id}/objectives",
    response_model=SuccessResponse[ObjectiveListResponse],
    summary="Get Employee Objectives",
    description="Get all objectives for a specific employee. Employees can view their own objectives, managers can view their direct reports' objectives.",
)
async def get_employee_objectives(
    employee_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
    service: PerformanceService = Depends(PerformanceService),
):
    """Get all objectives for an employee."""
    try:
        objectives = await service.get_employee_objectives(
            db=db,
            employee_id=employee_id,
            current_user_id=current_user.employee_id
        )
        
        # Convert to response schemas
        objective_responses = []
        for obj in objectives:
            response = ObjectiveResponse.model_validate(obj)
            
            # Add names
            if obj.employee:
                response.employee_name = f"{obj.employee.first_name} {obj.employee.last_name}"
            if obj.manager:
                response.manager_name = f"{obj.manager.first_name} {obj.manager.last_name}"
            
            # Add latest assessment/review if available
            if obj.self_assessments:
                latest_assessment = max(obj.self_assessments, key=lambda x: x.submission_date)
                response.latest_self_assessment = latest_assessment
            if obj.manager_reviews:
                latest_review = max(obj.manager_reviews, key=lambda x: x.review_date)
                response.latest_manager_review = latest_review
            
            objective_responses.append(response)
        
        return SuccessResponse[ObjectiveListResponse](
            data=ObjectiveListResponse(
                objectives=objective_responses,
                total=len(objective_responses)
            )
        )
    except ForbiddenError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve objectives"
        )


@router.patch(
    "/objectives/{objective_id}",
    response_model=SuccessResponse[ObjectiveResponse],
    summary="Update Objective",
    description="Update an existing objective. Only the manager who created the objective can update it.",
)
async def update_objective(
    objective_id: int,
    update_data: ObjectiveUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
    service: PerformanceService = Depends(PerformanceService),
):
    """Update an objective."""
    try:
        objective = await service.update_objective(
            db=db,
            objective_id=objective_id,
            update_data=update_data,
            current_user_id=current_user.employee_id
        )
        
        response = ObjectiveResponse.model_validate(objective)
        
        return SuccessResponse[ObjectiveResponse](
            data=response,
            message="Objective updated successfully"
        )
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except ForbiddenError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update objective"
        )


@router.post(
    "/self-assessments",
    response_model=SuccessResponse[SelfAssessmentResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Submit Self-Assessment",
    description="Submit a self-assessment for an objective. Employees can only submit assessments for their own objectives.",
)
async def submit_self_assessment(
    assessment_data: SelfAssessmentCreate,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
    service: PerformanceService = Depends(PerformanceService),
):
    """Submit a self-assessment."""
    try:
        assessment = await service.submit_self_assessment(
            db=db,
            assessment_data=assessment_data,
            current_user_id=current_user.employee_id
        )
        
        response = SelfAssessmentResponse.model_validate(assessment)
        
        return SuccessResponse[SelfAssessmentResponse](
            data=response,
            message="Self-assessment submitted successfully"
        )
    except (NotFoundError, ForbiddenError, ValidationError) as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to submit self-assessment"
        )


@router.get(
    "/employees/{employee_id}/self-assessments",
    response_model=SuccessResponse[SelfAssessmentListResponse],
    summary="Get Employee Self-Assessments",
    description="Get all self-assessments for an employee. Employees can view their own assessments, managers can view their direct reports' assessments.",
)
async def get_employee_self_assessments(
    employee_id: int,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
    service: PerformanceService = Depends(PerformanceService),
):
    """Get all self-assessments for an employee."""
    try:
        assessments = await service.get_employee_self_assessments(
            db=db,
            employee_id=employee_id,
            current_user_id=current_user.employee_id
        )
        
        # Convert to response schemas
        assessment_responses = [
            SelfAssessmentResponse.model_validate(assessment)
            for assessment in assessments
        ]
        
        return SuccessResponse[SelfAssessmentListResponse](
            data=SelfAssessmentListResponse(
                assessments=assessment_responses,
                total=len(assessment_responses)
            )
        )
    except ForbiddenError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve self-assessments"
        )


@router.patch(
    "/self-assessments/{assessment_id}",
    response_model=SuccessResponse[SelfAssessmentResponse],
    summary="Update Self-Assessment",
    description="Update an existing self-assessment. Only the employee who submitted it can update it.",
)
async def update_self_assessment(
    assessment_id: int,
    update_data: SelfAssessmentUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
    service: PerformanceService = Depends(PerformanceService),
):
    """Update a self-assessment."""
    try:
        assessment = await service.update_self_assessment(
            db=db,
            assessment_id=assessment_id,
            update_data=update_data,
            current_user_id=current_user.employee_id
        )
        
        response = SelfAssessmentResponse.model_validate(assessment)
        
        return SuccessResponse[SelfAssessmentResponse](
            data=response,
            message="Self-assessment updated successfully"
        )
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except ForbiddenError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update self-assessment"
        )


@router.post(
    "/manager-reviews",
    response_model=SuccessResponse[ManagerReviewResponse],
    status_code=status.HTTP_201_CREATED,
    summary="Submit Manager Review",
    description="Submit a manager review for an objective. Managers can only review objectives they manage.",
)
async def submit_manager_review(
    review_data: ManagerReviewCreate,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
    service: PerformanceService = Depends(PerformanceService),
):
    """Submit a manager review."""
    try:
        review = await service.submit_manager_review(
            db=db,
            review_data=review_data,
            current_user_id=current_user.employee_id
        )
        
        response = ManagerReviewResponse.model_validate(review)
        
        # Add manager name if available
        if review.manager:
            response.manager_name = f"{review.manager.first_name} {review.manager.last_name}"
        
        return SuccessResponse[ManagerReviewResponse](
            data=response,
            message="Manager review submitted successfully"
        )
    except (NotFoundError, ForbiddenError, ValidationError) as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to submit manager review"
        )


@router.patch(
    "/manager-reviews/{review_id}",
    response_model=SuccessResponse[ManagerReviewResponse],
    summary="Update Manager Review",
    description="Update an existing manager review. Only the manager who submitted it can update it.",
)
async def update_manager_review(
    review_id: int,
    update_data: ManagerReviewUpdate,
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
    service: PerformanceService = Depends(PerformanceService),
):
    """Update a manager review."""
    try:
        review = await service.update_manager_review(
            db=db,
            review_id=review_id,
            update_data=update_data,
            current_user_id=current_user.employee_id
        )
        
        response = ManagerReviewResponse.model_validate(review)
        
        return SuccessResponse[ManagerReviewResponse](
            data=response,
            message="Manager review updated successfully"
        )
    except NotFoundError as e:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=str(e)
        )
    except ForbiddenError as e:
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to update manager review"
        )


@router.get(
    "/employees/{employee_id}/performance-scores",
    response_model=SuccessResponse[PerformanceScoreListResponse],
    summary="Get Performance Scores",
    description="Get performance scores for an employee. Employees can view their own scores, managers can view their direct reports' scores.",
)
async def get_employee_performance_scores(
    employee_id: int,
    year: Optional[int] = Query(None, description="Filter by specific year"),
    calculate: bool = Query(False, description="Recalculate score for current year"),
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
    service: PerformanceService = Depends(PerformanceService),
):
    """Get performance scores for an employee."""
    try:
        # If calculate is True and year is provided, calculate/recalculate the score
        if calculate and year:
            score = await service.calculate_performance_score(
                db=db,
                employee_id=employee_id,
                year=year
            )
            
            # Return just the calculated score
            return SuccessResponse[PerformanceScoreListResponse](
                data=PerformanceScoreListResponse(
                    scores=[PerformanceScoreResponse.model_validate(score)],
                    total=1
                ),
                message=f"Performance score calculated for year {year}"
            )
        
        # Otherwise, get existing scores
        scores = await service.get_employee_performance_scores(
            db=db,
            employee_id=employee_id,
            current_user_id=current_user.employee_id
        )
        
        # Filter by year if specified
        if year:
            scores = [s for s in scores if s.review_year == year]
        
        # Convert to response schemas
        score_responses = [
            PerformanceScoreResponse.model_validate(score)
            for score in scores
        ]
        
        return SuccessResponse[PerformanceScoreListResponse](
            data=PerformanceScoreListResponse(
                scores=score_responses,
                total=len(score_responses)
            )
        )
    except (NotFoundError, ForbiddenError, ValidationError) as e:
        raise HTTPException(
            status_code=status.HTTP_400_BAD_REQUEST,
            detail=str(e)
        )
    except Exception as e:
        raise HTTPException(
            status_code=status.HTTP_500_INTERNAL_SERVER_ERROR,
            detail="Failed to retrieve performance scores"
        )