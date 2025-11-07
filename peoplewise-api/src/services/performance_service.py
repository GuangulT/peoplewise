from typing import List, Optional, Tuple
from datetime import date, datetime
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload, joinedload
from sqlalchemy import and_, or_, func, extract
from decimal import Decimal

from src.models.performance import Objective, SelfAssessment, ManagerReview, PerformanceScore
from src.models.employee import Employee
from src.schemas.performance import (
    ObjectiveCreate, ObjectiveUpdate, ObjectiveResponse,
    SelfAssessmentCreate, SelfAssessmentUpdate, SelfAssessmentResponse,
    ManagerReviewCreate, ManagerReviewUpdate, ManagerReviewResponse,
    PerformanceScoreResponse
)
from src.core.exceptions import NotFoundError, ForbiddenError, ValidationError


class PerformanceService:
    """Service for managing performance reviews, objectives, and assessments."""
    
    # Objective CRUD operations
    async def create_objective(
        self, db: AsyncSession, objective_data: ObjectiveCreate, current_user_id: int
    ) -> Objective:
        """Create a new objective for an employee."""
        # Validate that the manager has permission to create objectives
        if objective_data.manager_id != current_user_id:
            # Check if current user is HR or has admin privileges
            # For now, only the specified manager can create objectives
            raise ForbiddenError("Only the assigned manager can create objectives for this employee")
        
        # Validate employee exists
        employee_stmt = select(Employee).where(Employee.employee_id == objective_data.employee_id)
        employee_result = await db.execute(employee_stmt)
        employee = employee_result.scalar_one_or_none()
        if not employee:
            raise NotFoundError(f"Employee with ID {objective_data.employee_id} not found")
        
        # Validate manager exists
        manager_stmt = select(Employee).where(Employee.employee_id == objective_data.manager_id)
        manager_result = await db.execute(manager_stmt)
        manager = manager_result.scalar_one_or_none()
        if not manager:
            raise NotFoundError(f"Manager with ID {objective_data.manager_id} not found")
        
        # Create objective
        db_objective = Objective(**objective_data.model_dump())
        db.add(db_objective)
        await db.commit()
        await db.refresh(db_objective)
        
        return db_objective
    
    async def get_employee_objectives(
        self, db: AsyncSession, employee_id: int, current_user_id: int
    ) -> List[Objective]:
        """Get all objectives for an employee."""
        # Check permissions - employee can see their own, manager can see their reports
        stmt = select(Objective).where(
            Objective.employee_id == employee_id
        ).options(
            selectinload(Objective.self_assessments),
            selectinload(Objective.manager_reviews)
        )
        
        result = await db.execute(stmt)
        objectives = result.scalars().all()
        
        # Verify current user has permission to view
        if objectives and current_user_id != employee_id:
            # Check if current user is the manager
            if not any(obj.manager_id == current_user_id for obj in objectives):
                raise ForbiddenError("You don't have permission to view these objectives")
        
        return objectives
    
    async def update_objective(
        self, db: AsyncSession, objective_id: int, update_data: ObjectiveUpdate, current_user_id: int
    ) -> Objective:
        """Update an objective."""
        # Get objective
        stmt = select(Objective).where(Objective.objective_id == objective_id)
        result = await db.execute(stmt)
        objective = result.scalar_one_or_none()
        
        if not objective:
            raise NotFoundError(f"Objective with ID {objective_id} not found")
        
        # Check permissions - only the manager who created it can update
        if objective.manager_id != current_user_id:
            raise ForbiddenError("Only the manager who created the objective can update it")
        
        # Update fields
        update_dict = update_data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(objective, field, value)
        
        await db.commit()
        await db.refresh(objective)
        
        return objective
    
    # Self-assessment operations
    async def submit_self_assessment(
        self, db: AsyncSession, assessment_data: SelfAssessmentCreate, current_user_id: int
    ) -> SelfAssessment:
        """Submit a self-assessment for an objective."""
        # Get the objective to verify ownership
        stmt = select(Objective).where(Objective.objective_id == assessment_data.objective_id)
        result = await db.execute(stmt)
        objective = result.scalar_one_or_none()
        
        if not objective:
            raise NotFoundError(f"Objective with ID {assessment_data.objective_id} not found")
        
        # Verify the current user is the employee for this objective
        if objective.employee_id != current_user_id:
            raise ForbiddenError("You can only submit self-assessments for your own objectives")
        
        # Check if assessment already exists for this objective
        existing_stmt = select(SelfAssessment).where(
            SelfAssessment.objective_id == assessment_data.objective_id
        )
        existing_result = await db.execute(existing_stmt)
        existing = existing_result.scalar_one_or_none()
        
        if existing:
            raise ValidationError("Self-assessment already exists for this objective")
        
        # Create self-assessment
        db_assessment = SelfAssessment(**assessment_data.model_dump())
        db.add(db_assessment)
        await db.commit()
        await db.refresh(db_assessment)
        
        return db_assessment
    
    async def get_employee_self_assessments(
        self, db: AsyncSession, employee_id: int, current_user_id: int
    ) -> List[SelfAssessment]:
        """Get all self-assessments for an employee."""
        # Join with objectives to filter by employee
        stmt = (
            select(SelfAssessment)
            .join(Objective)
            .where(Objective.employee_id == employee_id)
            .options(joinedload(SelfAssessment.objective))
        )
        
        result = await db.execute(stmt)
        assessments = result.scalars().all()
        
        # Check permissions
        if assessments and current_user_id != employee_id:
            # Check if current user is the manager
            objectives = [a.objective for a in assessments]
            if not any(obj.manager_id == current_user_id for obj in objectives):
                raise ForbiddenError("You don't have permission to view these assessments")
        
        return assessments
    
    async def update_self_assessment(
        self, db: AsyncSession, assessment_id: int, update_data: SelfAssessmentUpdate, current_user_id: int
    ) -> SelfAssessment:
        """Update a self-assessment."""
        # Get assessment with objective
        stmt = (
            select(SelfAssessment)
            .where(SelfAssessment.self_assessment_id == assessment_id)
            .options(joinedload(SelfAssessment.objective))
        )
        result = await db.execute(stmt)
        assessment = result.scalar_one_or_none()
        
        if not assessment:
            raise NotFoundError(f"Self-assessment with ID {assessment_id} not found")
        
        # Check permissions - only the employee can update their own assessment
        if assessment.objective.employee_id != current_user_id:
            raise ForbiddenError("You can only update your own self-assessments")
        
        # Update fields
        update_dict = update_data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(assessment, field, value)
        
        await db.commit()
        await db.refresh(assessment)
        
        return assessment
    
    # Manager review operations
    async def submit_manager_review(
        self, db: AsyncSession, review_data: ManagerReviewCreate, current_user_id: int
    ) -> ManagerReview:
        """Submit a manager review for an objective."""
        # Verify the reviewer is the specified manager
        if review_data.manager_id != current_user_id:
            raise ForbiddenError("You can only submit reviews as yourself")
        
        # Get the objective to verify manager relationship
        stmt = select(Objective).where(Objective.objective_id == review_data.objective_id)
        result = await db.execute(stmt)
        objective = result.scalar_one_or_none()
        
        if not objective:
            raise NotFoundError(f"Objective with ID {review_data.objective_id} not found")
        
        # Verify the current user is the manager for this objective
        if objective.manager_id != current_user_id:
            raise ForbiddenError("You can only review objectives you manage")
        
        # Check if review already exists
        existing_stmt = select(ManagerReview).where(
            and_(
                ManagerReview.objective_id == review_data.objective_id,
                ManagerReview.manager_id == review_data.manager_id
            )
        )
        existing_result = await db.execute(existing_stmt)
        existing = existing_result.scalar_one_or_none()
        
        if existing:
            raise ValidationError("Manager review already exists for this objective")
        
        # Create manager review
        db_review = ManagerReview(**review_data.model_dump())
        db.add(db_review)
        await db.commit()
        await db.refresh(db_review)
        
        return db_review
    
    async def update_manager_review(
        self, db: AsyncSession, review_id: int, update_data: ManagerReviewUpdate, current_user_id: int
    ) -> ManagerReview:
        """Update a manager review."""
        # Get review
        stmt = select(ManagerReview).where(ManagerReview.manager_review_id == review_id)
        result = await db.execute(stmt)
        review = result.scalar_one_or_none()
        
        if not review:
            raise NotFoundError(f"Manager review with ID {review_id} not found")
        
        # Check permissions - only the manager who created it can update
        if review.manager_id != current_user_id:
            raise ForbiddenError("You can only update your own reviews")
        
        # Update fields
        update_dict = update_data.model_dump(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(review, field, value)
        
        await db.commit()
        await db.refresh(review)
        
        return review
    
    # Performance score calculation
    async def calculate_performance_score(
        self, db: AsyncSession, employee_id: int, year: int
    ) -> PerformanceScore:
        """Calculate or recalculate performance score for an employee for a given year."""
        # Get all objectives for the employee in the given year
        stmt = (
            select(Objective)
            .where(
                and_(
                    Objective.employee_id == employee_id,
                    extract('year', Objective.created_at) == year
                )
            )
            .options(
                selectinload(Objective.self_assessments),
                selectinload(Objective.manager_reviews)
            )
        )
        
        result = await db.execute(stmt)
        objectives = result.scalars().all()
        
        if not objectives:
            raise ValidationError(f"No objectives found for employee {employee_id} in year {year}")
        
        # Calculate metrics
        total_objectives = len(objectives)
        completed_objectives = 0
        self_ratings = []
        manager_ratings = []
        
        for obj in objectives:
            # Check if objective has both self-assessment and manager review
            has_self_assessment = bool(obj.self_assessments)
            has_manager_review = bool(obj.manager_reviews)
            
            if has_self_assessment and has_manager_review:
                completed_objectives += 1
            
            # Collect ratings
            for assessment in obj.self_assessments:
                if assessment.self_rating:
                    self_ratings.append(assessment.self_rating)
            
            for review in obj.manager_reviews:
                if review.manager_rating:
                    manager_ratings.append(review.manager_rating)
        
        # Calculate averages
        avg_self_rating = sum(self_ratings) / len(self_ratings) if self_ratings else 0
        avg_manager_rating = sum(manager_ratings) / len(manager_ratings) if manager_ratings else 0
        
        # Calculate final score (weighted average)
        # 40% completion rate, 30% self rating, 30% manager rating
        completion_rate = completed_objectives / total_objectives if total_objectives > 0 else 0
        score = (
            (completion_rate * 5 * 0.4) +  # Convert to 5-point scale
            (avg_self_rating * 0.3) +
            (avg_manager_rating * 0.3)
        )
        
        # Check if score already exists
        existing_stmt = select(PerformanceScore).where(
            and_(
                PerformanceScore.employee_id == employee_id,
                PerformanceScore.review_year == year
            )
        )
        existing_result = await db.execute(existing_stmt)
        existing_score = existing_result.scalar_one_or_none()
        
        if existing_score:
            # Update existing score
            existing_score.score = round(score, 2)
            db_score = existing_score
        else:
            # Create new score
            db_score = PerformanceScore(
                employee_id=employee_id,
                review_year=year,
                score=round(score, 2)
            )
            db.add(db_score)
        
        await db.commit()
        await db.refresh(db_score)
        
        # Add calculated metrics to response (these won't be stored in DB)
        db_score.total_objectives = total_objectives  # type: ignore
        db_score.completed_objectives = completed_objectives  # type: ignore
        db_score.average_self_rating = round(avg_self_rating, 2) if avg_self_rating else None  # type: ignore
        db_score.average_manager_rating = round(avg_manager_rating, 2) if avg_manager_rating else None  # type: ignore
        
        return db_score
    
    async def get_employee_performance_scores(
        self, db: AsyncSession, employee_id: int, current_user_id: int
    ) -> List[PerformanceScore]:
        """Get all performance scores for an employee."""
        # Get employee to check manager relationship
        emp_stmt = select(Employee).where(Employee.employee_id == employee_id)
        emp_result = await db.execute(emp_stmt)
        employee = emp_result.scalar_one_or_none()
        
        if not employee:
            raise NotFoundError(f"Employee with ID {employee_id} not found")
        
        # Check permissions
        if current_user_id != employee_id and employee.manager_id != current_user_id:
            raise ForbiddenError("You can only view your own scores or those of your direct reports")
        
        # Get scores
        stmt = (
            select(PerformanceScore)
            .where(PerformanceScore.employee_id == employee_id)
            .order_by(PerformanceScore.review_year.desc())
        )
        
        result = await db.execute(stmt)
        scores = result.scalars().all()
        
        # For each score, calculate the additional metrics
        for score in scores:
            # Get objectives for that year
            obj_stmt = (
                select(Objective)
                .where(
                    and_(
                        Objective.employee_id == employee_id,
                        extract('year', Objective.created_at) == score.review_year
                    )
                )
                .options(
                    selectinload(Objective.self_assessments),
                    selectinload(Objective.manager_reviews)
                )
            )
            
            obj_result = await db.execute(obj_stmt)
            objectives = obj_result.scalars().all()
            
            # Calculate metrics
            total_objectives = len(objectives)
            completed_objectives = 0
            self_ratings = []
            manager_ratings = []
            
            for obj in objectives:
                if obj.self_assessments and obj.manager_reviews:
                    completed_objectives += 1
                
                for assessment in obj.self_assessments:
                    if assessment.self_rating:
                        self_ratings.append(assessment.self_rating)
                
                for review in obj.manager_reviews:
                    if review.manager_rating:
                        manager_ratings.append(review.manager_rating)
            
            # Add metrics to score object
            score.total_objectives = total_objectives  # type: ignore
            score.completed_objectives = completed_objectives  # type: ignore
            score.average_self_rating = round(sum(self_ratings) / len(self_ratings), 2) if self_ratings else None  # type: ignore
            score.average_manager_rating = round(sum(manager_ratings) / len(manager_ratings), 2) if manager_ratings else None  # type: ignore
        
        return scores