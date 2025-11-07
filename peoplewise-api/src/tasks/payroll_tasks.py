from celery.utils.log import get_task_logger  # Celery's own logger
import structlog  # For application-consistent structured logging if preferred
from sqlalchemy.ext.asyncio import AsyncSession
from typing import List, Optional, Dict, Any
from datetime import datetime, timezone, date
from decimal import Decimal

from src.tasks.celery_app import celery_app
from src.db.database import AsyncSessionLocal  # To create a DB session for the task
from src.models.payroll import (
    PayrollRun,
    Payslip,
    PayslipAllowanceEntry,
    PayslipDeductionEntry,
    PayrollRunStatusEnum,
)
from src.models.employee import Employee  # For fetching employees
from src.services.payroll_service import (
    PayrollService,
)  # To get current salary (conceptual)
from src.services.payroll_calculator import PayrollCalculator
from src.services.s3_service import S3Service  # For saving payslip PDF (conceptual)

# from src.core.config import settings # If needed for specific task configurations

# Using Celery's logger for task-specific logging
celery_task_logger = get_task_logger(__name__)
# Or use structlog if configured for Celery workers too
app_structlog_logger = structlog.get_logger(__name__)


@celery_app.task(name="process_payroll_run", bind=True)
async def process_payroll_run_task(
    self,  # `bind=True` gives access to the task instance `self`
    payroll_run_id: int,
    department_ids: Optional[List[int]],
    employee_ids: Optional[List[int]],
    dry_run: bool,
):
    """
    Celery task to process a payroll run.
    MOCK IMPLEMENTATION.
    """
    app_structlog_logger.info(
        "process_payroll_run_task_started",
        payroll_run_id=payroll_run_id,
        department_ids=department_ids,
        employee_ids=employee_ids,
        dry_run=dry_run,
        celery_task_id=self.request.id,
    )

    db: AsyncSession = AsyncSessionLocal()  # Create a new session for this task
    # payroll_service = PayrollService() # Instantiate services directly
    # calculator = PayrollCalculator()
    # s3_service = S3Service() # Mocked, so direct instantiation is fine

    try:
        # 1. Fetch PayrollRun and update status to processing
        # In real app: payroll_run_orm = await db.get(PayrollRun, payroll_run_id)
        # if not payroll_run_orm: ... throw error ...
        # payroll_run_orm.status = PayrollRunStatusEnum.PROCESSING
        # payroll_run_orm.start_time = datetime.now(timezone.utc)
        # await db.commit()
        app_structlog_logger.info(
            "Payroll run status set to PROCESSING", payroll_run_id=payroll_run_id
        )

        # 2. Fetch target employees (mocked)
        # employees_to_process: List[Employee] = []
        # if employee_ids: ... fetch by ids ...
        # elif department_ids: ... fetch by depts ...
        # else: ... fetch all active ...
        # For mock, assume one employee
        mock_employee = Employee(
            id=1, first_name="John", last_name="Doe", email="john.doe@example.com"
        )
        employees_to_process = [mock_employee]
        app_structlog_logger.info(
            "Fetched employees for payroll",
            count=len(employees_to_process),
            payroll_run_id=payroll_run_id,
        )

        total_gross_for_run = Decimal(0)
        total_net_for_run = Decimal(0)
        total_deductions_for_run = Decimal(0)

        for emp_orm in employees_to_process:
            app_structlog_logger.info(
                "Processing employee for payroll",
                employee_id=emp_orm.id,
                payroll_run_id=payroll_run_id,
            )
            # 3. Fetch current salary (using mock PayrollService logic for this example)
            # This is tricky as PayrollService methods are async and expect a DB session.
            # For a real task, you'd either pass all needed data to the task,
            # or the task would have its own way to fetch data (e.g., via service methods that take a session).

            # Let's assume we have a way to get SalaryRead for the employee (mocked here)
            # This would typically involve a call to a payroll_service.get_employee_current_salary_for_payroll_task(db, emp_orm.id)
            mock_salary_details = {  # Simplified SalaryRead structure for mock
                "base_salary": Decimal("5000.00"),
                "allowances": [
                    {
                        "id": 1,
                        "allowance_type": "Bonus",
                        "amount": Decimal("500.00"),
                        "description": "",
                    }
                ],
                "deductions": [
                    {
                        "id": 1,
                        "deduction_type": "Tax",
                        "amount": Decimal("1000.00"),
                        "is_percentage": False,
                        "description": "",
                    }
                ],
            }

            # 4. Use PayrollCalculator
            # calculator_payload = PayrollCalculator().calculate_employee_payslip_data(
            #     current_salary=mock_salary_details_as_schema, # Convert dict to SalaryRead if needed by calc
            #     month=payroll_run_orm.month,
            #     year=payroll_run_orm.year
            # )
            # For mock, using simplified direct calculation:
            base_salary = mock_salary_details["base_salary"]
            current_allowances_val = sum(
                a["amount"] for a in mock_salary_details["allowances"]
            )
            current_deductions_val = sum(
                d["amount"] for d in mock_salary_details["deductions"]
            )
            gross_pay = base_salary + current_allowances_val
            net_pay = gross_pay - current_deductions_val

            calculated_payslip_data = {
                "base_salary": base_salary,
                "gross_pay": gross_pay,
                "total_allowances": current_allowances_val,
                "total_deductions": current_deductions_val,
                "net_pay": net_pay,
                "allowance_entries_data": [
                    {"allowance_type": a["allowance_type"], "amount": a["amount"]}
                    for a in mock_salary_details["allowances"]
                ],
                "deduction_entries_data": [
                    {"deduction_type": d["deduction_type"], "amount": d["amount"]}
                    for d in mock_salary_details["deductions"]
                ],
            }

            total_gross_for_run += calculated_payslip_data["gross_pay"]
            total_net_for_run += calculated_payslip_data["net_pay"]
            total_deductions_for_run += calculated_payslip_data["total_deductions"]

            if not dry_run:
                # 5. Create Payslip and related entries (mocked)
                # payslip_orm = Payslip(payroll_run_id=payroll_run_id, employee_id=emp_orm.id, ...)
                # db.add(payslip_orm)
                # ... add allowance/deduction entries ...
                # await db.flush() # To get payslip_orm.id for entries if not using mock IDs

                # 6. Conceptually generate PDF and upload to S3 (mocked)
                # pdf_content = generate_payslip_pdf(calculated_payslip_data, emp_orm)
                # s3_path = s3_service.upload_file_bytes(pdf_content, f"payslips/{year}/{month}/payslip_{emp_orm.id}.pdf", "application/pdf")
                # payslip_orm.s3_payslip_url = s3_path
                app_structlog_logger.info(
                    "Payslip record created (mock)",
                    employee_id=emp_orm.id,
                    payroll_run_id=payroll_run_id,
                )
            else:
                app_structlog_logger.info(
                    "Dry run: Payslip calculated but not saved",
                    employee_id=emp_orm.id,
                    payroll_run_id=payroll_run_id,
                )

        # 7. Update PayrollRun with totals and status "completed"
        # payroll_run_orm.status = PayrollRunStatusEnum.COMPLETED
        # payroll_run_orm.end_time = datetime.now(timezone.utc)
        # payroll_run_orm.total_employees_processed = len(employees_to_process)
        # payroll_run_orm.total_gross_pay = total_gross_for_run
        # ... etc.
        # await db.commit()
        app_structlog_logger.info(
            "Payroll run COMPLETED (mock)",
            payroll_run_id=payroll_run_id,
            total_employees=len(employees_to_process),
        )

    except Exception as e:
        app_structlog_logger.error(
            "process_payroll_run_task_failed",
            payroll_run_id=payroll_run_id,
            error=str(e),
            exc_info=True,
        )
        # Update PayrollRun status to FAILED
        # if payroll_run_orm: payroll_run_orm.status = PayrollRunStatusEnum.FAILED; await db.commit()
        # Re-raise the exception so Celery knows the task failed
        raise
    finally:
        await db.close()
        app_structlog_logger.info(
            "process_payroll_run_task_finished", payroll_run_id=payroll_run_id
        )
