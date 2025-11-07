# peoplewise-api/src/api/v1/endpoints/attendance.py
from __future__ import annotations

from datetime import date
from typing import Optional, Literal

import sqlalchemy as sa
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncSession

from src.db.database import get_db
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser
from sqlalchemy import bindparam

router = APIRouter()

# ---------- Helpers ----------
def _group_expr(group: str):
    # Returns SQL expressions for grouping by day/week/month and the label/period
    if group == "day":
        # YYYY-MM-DD
        return sa.text("to_char(a.check_in_at::date, 'YYYY-MM-DD')"), "day"
    if group == "week":
        # ISO week: YYYY-IW
        return sa.text("to_char(a.check_in_at::date, 'IYYY-IW')"), "week"
    # month
    return sa.text("to_char(a.check_in_at::date, 'YYYY-MM')"), "month"


def _dept_filter():
    # Join to employees/departments only if dept filter provided
    return sa.text(
        """
        FROM attendance a
        JOIN employee e ON e.employee_id = a.employee_id
        LEFT JOIN department d ON d.department_id = e.department_id
        WHERE (:from_date IS NULL OR a.check_in_at::date >= :from_date)
          AND (:to_date   IS NULL OR a.check_in_at::date <= :to_date)
          AND (:dept_name IS NULL OR d.dept_name = :dept_name)
        """
    )


# ---------- Public aggregate (no auth) ----------
@router.get(
    "/summary",
    summary="Attendance Summary",
    description="Returns attendance counts by period (day/week/month) and by status.",
)
async def attendance_summary(
    from_: Optional[date] = Query(None, alias="from"),
    to_: Optional[date]   = Query(None, alias="to"),
    dept: Optional[str]   = Query(None),
    group: Literal["day", "week", "month"] = Query("day"),
    db: AsyncSession = Depends(get_db),
):
    """
    Output rows look like:
    {
      "period": "2025-09-10" | "2025-37" | "2025-09",
      "present": 12, "remote": 3, "pto": 1, "sick": 0, "absent": 2
    }
    """
    period_expr, _ = _group_expr(group)

    sql = sa.text(
        f"""
        WITH base AS (
          SELECT
            {period_expr} AS period,
            a.status
          {_dept_filter()}
        )
        SELECT
          period,
          COUNT(*) FILTER (WHERE status = 'present') AS present,
          COUNT(*) FILTER (WHERE status = 'remote')  AS remote,
          COUNT(*) FILTER (WHERE status = 'pto')     AS pto,
          COUNT(*) FILTER (WHERE status = 'sick')    AS sick,
          COUNT(*) FILTER (WHERE status = 'absent')  AS absent
        FROM base
        GROUP BY period
        ORDER BY period
        """
    ).bindparams(
        # 👇 Tell asyncpg the parameter types up front
        bindparam("from_date", type_=sa.Date),
        bindparam("to_date",   type_=sa.Date),
        bindparam("dept_name", type_=sa.String),
    )

    params = {
        "from_date": from_,
        "to_date": to_,
        "dept_name": dept,
    }

    rows = (await db.execute(sql, params)).mappings().all()

    return [
        {
            "period": r["period"],
            "present": int(r["present"] or 0),
            "remote":  int(r["remote"]  or 0),
            "pto":     int(r["pto"]     or 0),
            "sick":    int(r["sick"]    or 0),
            "absent":  int(r["absent"]  or 0),
        }
        for r in rows
    ]


# ---------- Protected endpoints (keep auth) ----------
@router.get(
    "",
    summary="List attendance (filtered)",
    description="Raw attendance rows, protected.",
)
async def list_attendance(
    employee_id: Optional[int] = Query(None),
    from_: Optional[date] = Query(None, alias="from"),
    to_: Optional[date] = Query(None, alias="to"),
    db: AsyncSession = Depends(get_db),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    where = ["1=1"]
    if employee_id:
        where.append("a.employee_id = :employee_id")
    if from_:
        where.append("a.check_in_at::date >= :from_date")
    if to_:
        where.append("a.check_in_at::date <= :to_date")

    sql = sa.text(
        f"""
        SELECT
          a.attendance_id,
          a.employee_id,
          a.check_in_at,
          a.check_out_at,
          a.status::text AS status,
          a.notes
        FROM attendance a
        WHERE {' AND '.join(where)}
        ORDER BY a.check_in_at DESC
        """
    )
    params = {
        "employee_id": employee_id,
        "from_date": from_,
        "to_date": to_,
    }
    rows = (await db.execute(sql, params)).mappings().all()
    return [dict(r) for r in rows]


