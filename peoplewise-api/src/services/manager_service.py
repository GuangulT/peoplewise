# src/services/manager_service.py
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, func, case
from src.models.employee import Employee
from src.models.department import Department
from src.models.performance import PerformanceScore, Objective
from src.models.leave import LeaveRequest
from src.models.recruitment import JobOpening
from src.schemas.manager import ManagerDashboardResponse, ManagerKPI, ManagerTeamMember
from sqlalchemy import cast, String

async def get_manager_dashboard_data(db: AsyncSession, manager_id: int) -> ManagerDashboardResponse:
    """
    ORM-based equivalent of the SQL KPI query.
    No raw text; uses SQLAlchemy ORM + functions.
    """

    # --- Base subquery: team employees under this manager (using employee.manager_id)
    team_subq = (
        select(Employee.employee_id)
        .where(Employee.manager_id == manager_id)
        .subquery()
    )

    # --- KPI metrics

    # headcount
    headcount_q = await db.scalar(select(func.count()).select_from(team_subq))

    # open roles (global, not manager-specific)
    open_roles_q = await db.scalar(
    select(func.count())
    .select_from(JobOpening)
    .where(cast(JobOpening.status, String).in_(["open", "active"]))
)

    # average performance score (latest by review_year)
    latest_perf_subq = (
        select(
            PerformanceScore.employee_id,
            func.max(PerformanceScore.review_year).label("latest_year")
        )
        .where(PerformanceScore.employee_id.in_(select(team_subq.c.employee_id)))
        .group_by(PerformanceScore.employee_id)
        .subquery()
    )

    perf_avg_q = await db.scalar(
        select(func.avg(PerformanceScore.score))
        .join(
            latest_perf_subq,
            (PerformanceScore.employee_id == latest_perf_subq.c.employee_id)
            & (PerformanceScore.review_year == latest_perf_subq.c.latest_year),
        )
    )

    # objectives on track %
    latest_obj_subq = (
        select(
            Objective.employee_id,
            func.max(Objective.due_date).label("latest_due"),
        )
        .where(Objective.employee_id.in_(select(team_subq.c.employee_id)))
        .group_by(Objective.employee_id)
        .subquery()
    )

    obj_on_track_q = await db.scalar(
        select(
            func.coalesce(
                func.avg(
                    case(
                        (
                            func.lower(Objective.status).in_(
                                ["in_progress", "on_track", "open"]
                            ),
                            1,
                        ),
                        else_=0,
                    )
                    * 100
                ),
                0,
            )
        )
        .join(
            latest_obj_subq,
            (Objective.employee_id == latest_obj_subq.c.employee_id)
            & (Objective.due_date == latest_obj_subq.c.latest_due),
        )
    )

    # leave conflicts next 14 days
    leave_conflicts_q = await db.scalar(
        select(func.count())
        .select_from(LeaveRequest)
        .where(
            LeaveRequest.employee_id.in_(select(team_subq.c.employee_id)),
            LeaveRequest.start_date <= func.current_date() + func.cast("14 days", type_=db.bind.dialect.type_descriptor(func.interval())),
            LeaveRequest.end_date >= func.current_date(),
            LeaveRequest.status.in_(["approved", "pending"]),
        )
    )

    # --- team snapshot (from ORM joins)
    team_rows = (
        await db.execute(
            select(
                Employee.manager_id,
                Employee.employee_id,
                Employee.first_name,
                Employee.last_name,
                Department.dept_name,
                PerformanceScore.score,
                Objective.status,
                Employee.hire_date,
            )
            .select_from(Employee)
            .join(Department, Department.department_id == Employee.department_id)
            .outerjoin(PerformanceScore, PerformanceScore.employee_id == Employee.employee_id)
            .outerjoin(Objective, Objective.employee_id == Employee.employee_id)
            .where(
                Employee.manager_id == manager_id,
            )
        )
    ).mappings().all()

    team_data = [
        ManagerTeamMember(
            employee_id=row["employee_id"],
            first_name=row["first_name"],
            last_name=row["last_name"],
            job_title=getattr(row, "job_title", None),
            dept_name=row["dept_name"],
            last_score=row["score"],
            objective_status=row["status"],
            hire_date=row["hire_date"],
        )
        for row in team_rows
    ]

    # --- package results
    kpi = ManagerKPI(
        headcount=headcount_q or 0,
        open_roles=open_roles_q or 0,
        avg_perf_score=round(perf_avg_q or 0, 2),
        objectives_on_track_pct=round(obj_on_track_q or 0, 2),
        leave_conflicts_14d=leave_conflicts_q or 0,
    )

    return ManagerDashboardResponse(success=True, manager_id=manager_id, kpis=kpi, team=team_data)
