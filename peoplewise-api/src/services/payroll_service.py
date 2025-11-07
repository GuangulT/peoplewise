from typing import List, Optional, Tuple, Any
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.future import select
from sqlalchemy.orm import selectinload
from sqlalchemy import func, desc, and_, or_
from decimal import Decimal, ROUND_HALF_UP
from datetime import datetime, timezone, date

from src.models.payroll import (
    Salary,
    SalaryAllowance,
    SalaryDeduction,
    PayFrequencyEnum,
    PayrollRun,
    PayrollRunStatusEnum,
    Payslip,
    PayslipAllowanceEntry,
    PayslipDeductionEntry,
    CompensationReview,
    Bonus,
)
from src.models.employee import Employee
from src.schemas.payroll import (
    SalaryCreate,
    SalaryRead,
    SalaryUpdate,
    SalaryAllowanceRead,
    SalaryDeductionRead,
    SalaryAllowanceCreate,
    SalaryDeductionCreate,
    CompensationReviewCreate,
    CompensationReviewRead,
    CompensationReviewUpdate,
    BonusCreate,
    BonusRead,
    BonusUpdate,
    PayrollRunCreate,
    PayrollRunRead,
    PayslipRead,
)
from src.schemas.common import PaginationInfo
from src.core.pagination import PaginationParams
from src.services.payroll_calculator import PayrollCalculator
import structlog

# Remove mock data - using real database operations
logger = structlog.get_logger(__name__)


class PayrollService:
    def __init__(self):
        self.calculator = PayrollCalculator()

    def _calculate_net_salary(
        self,
        base_salary: Decimal,
        allowances: List[SalaryAllowanceRead],
        deductions: List[SalaryDeductionRead],
    ) -> Decimal:
        total_allowances = sum(allow.amount for allow in allowances)

        total_deductions_amount = Decimal(0)
        for ded in deductions:
            if ded.is_percentage:
                total_deductions_amount += base_salary * (ded.amount / Decimal(100))
            else:
                total_deductions_amount += ded.amount

        net_salary = base_salary + total_allowances - total_deductions_amount
        return net_salary.quantize(Decimal("0.01"), rounding=ROUND_HALF_UP)

    async def _populate_salary_read(self, salary_orm: Salary) -> SalaryRead:
        """Helper to convert Salary ORM to SalaryRead schema, including calculated net_salary."""
        if salary_orm is None:
            return None  # type: ignore

        # Note: The database model differs from the service expectations
        # We need to adapt to the actual database structure
        net_salary = Decimal(str(salary_orm.amount))
        
        return SalaryRead(
            id=salary_orm.salary_id,
            employee_id=salary_orm.employee_id,
            base_salary=Decimal(str(salary_orm.amount)),
            currency="USD",  # Default currency - could be configurable
            pay_frequency=PayFrequencyEnum.MONTHLY,  # Default frequency
            effective_date=salary_orm.effective_date,
            is_current=True,  # Will be determined by service logic
            allowances=[],  # Will be populated separately
            deductions=[],  # Will be populated separately
            net_salary=net_salary,
            created_at=salary_orm.created_at,
            updated_at=salary_orm.updated_at,
        )

    async def create_employee_salary(
        self, db: AsyncSession, employee_id: int, salary_data: SalaryCreate
    ) -> Optional[SalaryRead]:
        logger.info(f"Creating salary for Employee ID {employee_id}", employee_id=employee_id)

        # Check if employee exists
        employee_check = await db.get(Employee, employee_id)
        if not employee_check:
            raise ValueError(f"Employee with ID {employee_id} not found.")

        # Create new salary record
        db_salary = Salary(
            employee_id=employee_id,
            amount=float(salary_data.base_salary),
            effective_date=salary_data.effective_date,
        )
        
        db.add(db_salary)
        await db.commit()
        await db.refresh(db_salary)

        # Create allowances for this salary
        for allowance_data in salary_data.allowances:
            db_allowance = SalaryAllowance(
                employee_id=employee_id,
                allowance_name=allowance_data.allowance_type,
                amount=float(allowance_data.amount),
                effective_date=salary_data.effective_date,
            )
            db.add(db_allowance)

        # Create deductions for this salary
        for deduction_data in salary_data.deductions:
            db_deduction = SalaryDeduction(
                employee_id=employee_id,
                deduction_name=deduction_data.deduction_type,
                amount=float(deduction_data.amount),
                effective_date=salary_data.effective_date,
            )
            db.add(db_deduction)

        await db.commit()
        
        return await self._populate_salary_read(db_salary)

    async def get_employee_current_salary(
        self, db: AsyncSession, employee_id: int
    ) -> Optional[SalaryRead]:
        logger.info(f"Getting current salary for Employee ID: {employee_id}")
        
        # Get the most recent salary for the employee
        stmt = select(Salary).where(
            Salary.employee_id == employee_id
        ).order_by(desc(Salary.effective_date)).limit(1)
        
        result = await db.execute(stmt)
        salary_orm = result.scalar_one_or_none()
        
        if not salary_orm:
            return None

        return await self._populate_salary_read(salary_orm)

    async def get_employee_salary_history(
        self, db: AsyncSession, employee_id: int, pagination: PaginationParams
    ) -> Tuple[List[SalaryRead], PaginationInfo]:
        logger.info(f"Getting salary history for Employee ID: {employee_id}")

        # Get total count
        count_stmt = select(func.count(Salary.salary_id)).where(
            Salary.employee_id == employee_id
        )
        total_result = await db.execute(count_stmt)
        total_items = total_result.scalar()

        # Get paginated salaries
        stmt = select(Salary).where(
            Salary.employee_id == employee_id
        ).order_by(desc(Salary.effective_date)).offset(pagination.offset).limit(pagination.limit)
        
        result = await db.execute(stmt)
        salary_orms = result.scalars().all()

        items_read: List[SalaryRead] = []
        for salary_orm in salary_orms:
            salary_read = await self._populate_salary_read(salary_orm)
            items_read.append(salary_read)

        total_pages = (total_items + pagination.limit - 1) // pagination.limit or 1
        page_info = PaginationInfo(
            page=pagination.page,
            limit=pagination.limit,
            total_items=total_items,
            total_pages=total_pages,
            has_next=pagination.page < total_pages,
            has_prev=pagination.page > 1,
        )
        return items_read, page_info

    async def update_employee_salary(
        self, db: AsyncSession, salary_id: int, salary_data: SalaryUpdate
    ) -> Optional[SalaryRead]:
        logger.info(f"Updating Salary ID {salary_id}")
        
        salary_orm = await db.get(Salary, salary_id)
        if not salary_orm:
            return None

        update_data = salary_data.model_dump(exclude_unset=True)
        
        # Update basic salary fields
        if "base_salary" in update_data:
            salary_orm.amount = float(update_data["base_salary"])
        if "effective_date" in update_data:
            salary_orm.effective_date = update_data["effective_date"]

        await db.commit()
        await db.refresh(salary_orm)

        return await self._populate_salary_read(salary_orm)


    # --- New Payroll Processing Methods ---
    
    async def process_payroll(
        self, db: AsyncSession, payroll_run_id: int, employee_ids: Optional[List[int]] = None
    ) -> PayrollRunRead:
        """Process payroll for given employees or all employees"""
        logger.info(f"Processing payroll run {payroll_run_id}")
        
        # Get payroll run
        payroll_run = await db.get(PayrollRun, payroll_run_id)
        if not payroll_run:
            raise ValueError(f"Payroll run {payroll_run_id} not found")
        
        # Update status to processing
        payroll_run.status = PayrollRunStatusEnum.PROCESSING
        await db.commit()
        
        # Get employees to process
        if employee_ids:
            stmt = select(Employee).where(Employee.employee_id.in_(employee_ids))
        else:
            stmt = select(Employee)
        
        result = await db.execute(stmt)
        employees = result.scalars().all()
        
        total_gross = Decimal(0)
        total_net = Decimal(0)
        total_deductions = Decimal(0)
        
        for employee in employees:
            # Get current salary
            current_salary = await self.get_employee_current_salary(db, employee.employee_id)
            if not current_salary:
                continue
                
            # Calculate payslip data
            payslip_data = self.calculator.calculate_employee_payslip_data(
                current_salary, payroll_run.pay_period_start.month, payroll_run.pay_period_start.year
            )
            
            # Create payslip
            payslip = Payslip(
                employee_id=employee.employee_id,
                payroll_run_id=payroll_run_id,
                gross_pay=float(payslip_data["gross_pay"]),
                total_allowances=float(payslip_data["total_allowances"]),
                total_deductions=float(payslip_data["total_deductions"]),
                net_pay=float(payslip_data["net_pay"]),
            )
            db.add(payslip)
            
            # Add to totals
            total_gross += payslip_data["gross_pay"]
            total_net += payslip_data["net_pay"]
            total_deductions += payslip_data["total_deductions"]
        
        # Update payroll run status
        payroll_run.status = PayrollRunStatusEnum.COMPLETED
        await db.commit()
        
        return PayrollRunRead.model_validate(payroll_run)
    
    async def add_bonus(
        self, db: AsyncSession, bonus_data: BonusCreate
    ) -> BonusRead:
        """Add bonus to employee"""
        logger.info(f"Adding bonus for employee {bonus_data.employee_id}")
        
        # Check if employee exists
        employee = await db.get(Employee, bonus_data.employee_id)
        if not employee:
            raise ValueError(f"Employee {bonus_data.employee_id} not found")
        
        db_bonus = Bonus(
            employee_id=bonus_data.employee_id,
            bonus_amount=float(bonus_data.bonus_amount),
            bonus_date=bonus_data.bonus_date,
            bonus_type=bonus_data.bonus_type,
            description=bonus_data.description,
        )
        
        db.add(db_bonus)
        await db.commit()
        await db.refresh(db_bonus)
        
        return BonusRead.model_validate(db_bonus)
    
    async def create_compensation_review(
        self, db: AsyncSession, review_data: CompensationReviewCreate
    ) -> CompensationReviewRead:
        """Create compensation review"""
        logger.info(f"Creating compensation review for employee {review_data.employee_id}")
        
        # Check if employee and manager exist
        employee = await db.get(Employee, review_data.employee_id)
        if not employee:
            raise ValueError(f"Employee {review_data.employee_id} not found")
        
        manager = await db.get(Employee, review_data.manager_id)
        if not manager:
            raise ValueError(f"Manager {review_data.manager_id} not found")
        
        db_review = CompensationReview(
            employee_id=review_data.employee_id,
            manager_id=review_data.manager_id,
            review_date=review_data.review_date,
            raise_amount=float(review_data.raise_amount) if review_data.raise_amount else None,
            bonus_amount=float(review_data.bonus_amount) if review_data.bonus_amount else None,
            comments=review_data.comments,
        )
        
        db.add(db_review)
        await db.commit()
        await db.refresh(db_review)
        
        return CompensationReviewRead.model_validate(db_review)
    
    async def approve_salary_change(
        self, db: AsyncSession, review_id: int, employee_id: int
    ) -> Optional[SalaryRead]:
        """Approve salary change from compensation review"""
        logger.info(f"Approving salary change for review {review_id}")
        
        # Get compensation review
        review = await db.get(CompensationReview, review_id)
        if not review or review.employee_id != employee_id:
            raise ValueError(f"Compensation review {review_id} not found or not for employee {employee_id}")
        
        if not review.raise_amount:
            raise ValueError("No raise amount specified in review")
        
        # Get current salary
        current_salary = await self.get_employee_current_salary(db, employee_id)
        if not current_salary:
            raise ValueError(f"No current salary found for employee {employee_id}")
        
        # Create new salary record with raise
        new_amount = current_salary.base_salary + Decimal(str(review.raise_amount))
        
        new_salary = Salary(
            employee_id=employee_id,
            amount=float(new_amount),
            effective_date=review.review_date,
        )
        
        db.add(new_salary)
        await db.commit()
        await db.refresh(new_salary)
        
        return await self._populate_salary_read(new_salary)
    
    async def calculate_payroll_totals(
        self, db: AsyncSession, payroll_run_id: int
    ) -> dict:
        """Calculate totals for payroll run"""
        logger.info(f"Calculating totals for payroll run {payroll_run_id}")
        
        stmt = select(
            func.count(Payslip.payslip_id),
            func.sum(Payslip.gross_pay),
            func.sum(Payslip.total_allowances),
            func.sum(Payslip.total_deductions),
            func.sum(Payslip.net_pay),
        ).where(Payslip.payroll_run_id == payroll_run_id)
        
        result = await db.execute(stmt)
        count, gross_total, allowances_total, deductions_total, net_total = result.first()
        
        return {
            "total_employees": count or 0,
            "total_gross_pay": Decimal(str(gross_total or 0)),
            "total_allowances": Decimal(str(allowances_total or 0)),
            "total_deductions": Decimal(str(deductions_total or 0)),
            "total_net_pay": Decimal(str(net_total or 0)),
        }
    
    async def generate_payslip(
        self, db: AsyncSession, payslip_id: int
    ) -> Optional[PayslipRead]:
        """Generate payslip details"""
        logger.info(f"Generating payslip {payslip_id}")
        
        stmt = select(Payslip).where(Payslip.payslip_id == payslip_id).options(
            selectinload(Payslip.allowance_entries),
            selectinload(Payslip.deduction_entries)
        )
        
        result = await db.execute(stmt)
        payslip = result.scalar_one_or_none()
        
        if not payslip:
            return None
        
        return PayslipRead.model_validate(payslip)
    
    async def get_payroll_summary(
        self, db: AsyncSession, start_date: date, end_date: date
    ) -> dict:
        """Get payroll summary report"""
        logger.info(f"Getting payroll summary from {start_date} to {end_date}")
        
        stmt = select(
            func.count(Payslip.payslip_id),
            func.sum(Payslip.gross_pay),
            func.sum(Payslip.total_deductions),
            func.sum(Payslip.net_pay),
        ).join(PayrollRun).where(
            and_(
                PayrollRun.pay_period_start >= start_date,
                PayrollRun.pay_period_end <= end_date
            )
        )
        
        result = await db.execute(stmt)
        count, gross_total, deductions_total, net_total = result.first()
        
        return {
            "period_start": start_date,
            "period_end": end_date,
            "total_payslips": count or 0,
            "total_gross_pay": Decimal(str(gross_total or 0)),
            "total_deductions": Decimal(str(deductions_total or 0)),
            "total_net_pay": Decimal(str(net_total or 0)),
        }

    # --- Payroll Run and Payslip Methods (Updated) ---
    
    async def initiate_payroll_run(
        self,
        db: AsyncSession,
        run_data: PayrollRunCreate,
        user_id: int,
    ) -> PayrollRunRead:
        """Initiate a new payroll run"""
        logger.info(f"Initiating payroll run for {run_data.year}-{run_data.month}")
        
        # Calculate pay period dates based on month/year
        from calendar import monthrange
        
        year = run_data.year
        month = run_data.month
        _, last_day = monthrange(year, month)
        
        pay_period_start = date(year, month, 1)
        pay_period_end = date(year, month, last_day)
        pay_date = pay_period_end  # Pay on last day of month
        
        # Create PayrollRun record
        db_payroll_run = PayrollRun(
            pay_period_start=pay_period_start,
            pay_period_end=pay_period_end,
            pay_date=pay_date,
            status=PayrollRunStatusEnum.DRAFT,
        )
        
        db.add(db_payroll_run)
        await db.commit()
        await db.refresh(db_payroll_run)
        
        return PayrollRunRead.model_validate(db_payroll_run)

    async def list_payroll_runs(
        self, db: AsyncSession, pagination: PaginationParams
    ) -> Tuple[List[PayrollRunRead], PaginationInfo]:
        """List all payroll runs"""
        logger.info("Listing payroll runs")
        
        # Get total count
        count_stmt = select(func.count(PayrollRun.payroll_run_id))
        total_result = await db.execute(count_stmt)
        total_items = total_result.scalar()
        
        # Get paginated payroll runs
        stmt = select(PayrollRun).order_by(desc(PayrollRun.created_at)).offset(pagination.offset).limit(pagination.limit)
        
        result = await db.execute(stmt)
        payroll_runs = result.scalars().all()
        
        items_read = [PayrollRunRead.model_validate(run) for run in payroll_runs]
        
        total_pages = (total_items + pagination.limit - 1) // pagination.limit or 1
        page_info = PaginationInfo(
            page=pagination.page,
            limit=pagination.limit,
            total_items=total_items,
            total_pages=total_pages,
            has_next=pagination.page < total_pages,
            has_prev=pagination.page > 1,
        )
        return items_read, page_info

    async def get_payroll_run_status(
        self, db: AsyncSession, payroll_run_id: int
    ) -> Optional[PayrollRunRead]:
        """Get payroll run status"""
        logger.info(f"Getting status for PayrollRun ID: {payroll_run_id}")
        
        payroll_run = await db.get(PayrollRun, payroll_run_id)
        if not payroll_run:
            return None
            
        return PayrollRunRead.model_validate(payroll_run)

    async def get_employee_payslips(
        self,
        db: AsyncSession,
        employee_id: int,
        month: Optional[int],
        year: Optional[int],
        pagination: PaginationParams,
    ) -> Tuple[List[PayslipRead], PaginationInfo]:
        """Get employee payslips"""
        logger.info(f"Getting payslips for Employee ID {employee_id}")
        
        # Build query conditions
        conditions = [Payslip.employee_id == employee_id]
        
        if month or year:
            # Join with PayrollRun to filter by month/year
            if month:
                conditions.append(func.extract('month', PayrollRun.pay_period_start) == month)
            if year:
                conditions.append(func.extract('year', PayrollRun.pay_period_start) == year)
            
            # Count query with joins
            count_stmt = select(func.count(Payslip.payslip_id)).select_from(
                Payslip.join(PayrollRun)
            ).where(and_(*conditions))
            
            # Main query with joins
            stmt = select(Payslip).join(PayrollRun).where(
                and_(*conditions)
            ).options(
                selectinload(Payslip.allowance_entries),
                selectinload(Payslip.deduction_entries)
            ).order_by(desc(PayrollRun.pay_date)).offset(pagination.offset).limit(pagination.limit)
        else:
            # Count query without joins
            count_stmt = select(func.count(Payslip.payslip_id)).where(and_(*conditions))
            
            # Main query without joins
            stmt = select(Payslip).where(and_(*conditions)).options(
                selectinload(Payslip.allowance_entries),
                selectinload(Payslip.deduction_entries)
            ).order_by(desc(Payslip.payslip_id)).offset(pagination.offset).limit(pagination.limit)
        
        # Execute queries
        total_result = await db.execute(count_stmt)
        total_items = total_result.scalar()
        
        result = await db.execute(stmt)
        payslips = result.scalars().all()
        
        items_read = [PayslipRead.model_validate(payslip) for payslip in payslips]
        
        total_pages = (total_items + pagination.limit - 1) // pagination.limit or 1
        page_info = PaginationInfo(
            page=pagination.page,
            limit=pagination.limit,
            total_items=total_items,
            total_pages=total_pages,
            has_next=pagination.page < total_pages,
            has_prev=pagination.page > 1,
        )
        return items_read, page_info

    async def get_payslip_details(
        self, db: AsyncSession, payslip_id: int
    ) -> Optional[PayslipRead]:
        """Get payslip details"""
        logger.info(f"Getting details for Payslip ID: {payslip_id}")
        
        stmt = select(Payslip).where(Payslip.payslip_id == payslip_id).options(
            selectinload(Payslip.allowance_entries),
            selectinload(Payslip.deduction_entries)
        )
        
        result = await db.execute(stmt)
        payslip_orm = result.scalar_one_or_none()
        
        if not payslip_orm:
            return None
            
        return PayslipRead.model_validate(payslip_orm)

# Dependency for PayrollService
def get_payroll_service() -> PayrollService:
    return PayrollService()
