from datetime import date
from typing import Optional, List, Any
from fastapi import APIRouter, Depends, Query
from sqlalchemy.ext.asyncio import AsyncEngine
from sqlalchemy import text, bindparam
from sqlalchemy.types import Date, String

from src.db.database import engine  # your AsyncEngine
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser

router = APIRouter()

def params(from_: Optional[date], to_: Optional[date], dept: Optional[str]):
    return {"from_date": from_, "to_date": to_, "dept_name": dept}

# ---------- SUMMARY ----------
@router.get("/summary")
async def summary(
    from_: Optional[date] = Query(None, alias="from"),
    to_: Optional[date] = Query(None, alias="to"),
    dept: Optional[str] = Query(None),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    sql = text("""
      WITH base AS (
        SELECT e.employee_id, mr.manager_rating AS score, mr.review_date
        FROM managerreview mr
        JOIN objective o ON o.objective_id = mr.objective_id
        JOIN employee e  ON e.employee_id = o.employee_id
        LEFT JOIN department d ON d.department_id = e.department_id
        WHERE (:from_date IS NULL OR mr.review_date >= :from_date)
          AND (:to_date   IS NULL OR mr.review_date <= :to_date)
          AND (:dept_name IS NULL OR d.dept_name = :dept_name)
      ),
      latest AS (
        SELECT employee_id,
               MAX(review_date) AS last_review
        FROM base GROUP BY employee_id
      )
      SELECT
        (SELECT COUNT(DISTINCT employee_id) FROM base) AS employees_reviewed,
        COALESCE(ROUND(AVG(score)::numeric, 2), 0) AS avg_score,
        0::int AS overdue,  -- wire with your overdue logic if present
        (SELECT COUNT(*) FROM compensationreview cr
          WHERE (:from_date IS NULL OR cr.review_date >= :from_date)
            AND (:to_date   IS NULL OR cr.review_date <= :to_date)) AS promotions
      FROM base;
    """).bindparams(
        bindparam("from_date", type_=Date()),
        bindparam("to_date", type_=Date()),
        bindparam("dept_name", type_=String()),
    )
    async with engine.begin() as conn:
        row = (await conn.execute(sql, params(from_, to_, dept))).mappings().first()
    return row or {}

# ---------- TRENDS (monthly avg) ----------
@router.get("/trends")
async def trends(
    from_: Optional[date] = Query(None, alias="from"),
    to_: Optional[date] = Query(None, alias="to"),
    dept: Optional[str] = Query(None),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    sql = text("""
      SELECT
        TO_CHAR(mr.review_date, 'YYYY-MM') AS label,
        ROUND(AVG(mr.manager_rating)::numeric, 2) AS avg
      FROM managerreview mr
      JOIN objective o ON o.objective_id = mr.objective_id
      JOIN employee e  ON e.employee_id = o.employee_id
      LEFT JOIN department d ON d.department_id = e.department_id
      WHERE (:from_date IS NULL OR mr.review_date >= :from_date)
        AND (:to_date   IS NULL OR mr.review_date <= :to_date)
        AND (:dept_name IS NULL OR d.dept_name = :dept_name)
      GROUP BY 1
      ORDER BY 1;
    """).bindparams(
        bindparam("from_date", type_=Date()),
        bindparam("to_date", type_=Date()),
        bindparam("dept_name", type_=String()),
    )
    async with engine.begin() as conn:
        rows = (await conn.execute(sql, params(from_, to_, dept))).mappings().all()
    return rows

# ---------- RATING DISTRIBUTION (out of 10) ----------
@router.get("/distribution")
async def distribution(
    from_: Optional[date] = Query(None, alias="from"),
    to_: Optional[date] = Query(None, alias="to"),
    dept: Optional[str] = Query(None),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    sql = text("""
      WITH base AS (
        SELECT mr.manager_rating AS score
        FROM managerreview mr
        JOIN objective o ON o.objective_id = mr.objective_id
        JOIN employee e  ON e.employee_id = o.employee_id
        LEFT JOIN department d ON d.department_id = e.department_id
        WHERE (:from_date IS NULL OR mr.review_date >= :from_date)
          AND (:to_date   IS NULL OR mr.review_date <= :to_date)
          AND (:dept_name IS NULL OR d.dept_name = :dept_name)
      ),
      bins AS (
        SELECT CASE
          WHEN score < 6.0 THEN '0-5.9'
          WHEN score < 7.0 THEN '6.0-6.9'
          WHEN score < 8.0 THEN '7.0-7.9'
          WHEN score < 9.0 THEN '8.0-8.9'
          ELSE '9.0-10.0' END AS bucket
        FROM base
      )
      SELECT bucket, COUNT(*)::int AS count
      FROM bins
      GROUP BY bucket
      ORDER BY CASE bucket
        WHEN '0-5.9' THEN 1 WHEN '6.0-6.9' THEN 2
        WHEN '7.0-7.9' THEN 3 WHEN '8.0-8.9' THEN 4
        WHEN '9.0-10.0' THEN 5 END;
    """).bindparams(
        bindparam("from_date", type_=Date()),
        bindparam("to_date", type_=Date()),
        bindparam("dept_name", type_=String()),
    )
    async with engine.begin() as conn:
        rows = (await conn.execute(sql, params(from_, to_, dept))).mappings().all()
    return rows

# ---------- MANAGER KPIs ----------
@router.get("/manager/kpis")
async def manager_kpis(
    from_: Optional[date] = Query(None, alias="from"),
    to_: Optional[date] = Query(None, alias="to"),
    dept: Optional[str] = Query(None),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    sql = text("""
      SELECT
        m.employee_id AS manager_id,
        (m.first_name || ' ' || m.last_name) AS manager,
        ROUND(AVG(mr.manager_rating)::numeric, 2) AS avg_team_score,
        COUNT(*)::int AS reviews_done
      FROM managerreview mr
      JOIN objective o ON o.objective_id = mr.objective_id
      JOIN employee e  ON e.employee_id = o.employee_id
      LEFT JOIN employee m ON m.employee_id = e.manager_id
      LEFT JOIN department d ON d.department_id = e.department_id
      WHERE (:from_date IS NULL OR mr.review_date >= :from_date)
        AND (:to_date   IS NULL OR mr.review_date <= :to_date)
        AND (:dept_name IS NULL OR d.dept_name = :dept_name)
      GROUP BY 1,2
      ORDER BY avg_team_score DESC NULLS LAST;
    """).bindparams(
        bindparam("from_date", type_=Date()),
        bindparam("to_date", type_=Date()),
        bindparam("dept_name", type_=String()),
    )
    async with engine.begin() as conn:
        rows = (await conn.execute(sql, params(from_, to_, dept))).mappings().all()
    return rows

# ---------- MANAGER VARIANCE (consistency) ----------
@router.get("/manager/variance")
async def manager_variance(
    from_: Optional[date] = Query(None, alias="from"),
    to_: Optional[date] = Query(None, alias="to"),
    dept: Optional[str] = Query(None),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    sql = text("""
      SELECT
        m.employee_id AS manager_id,
        (m.first_name || ' ' || m.last_name) AS manager,
        ROUND(STDDEV_POP(mr.manager_rating)::numeric,2) AS rating_stdev,
        COUNT(*)::int AS n
      FROM managerreview mr
      JOIN objective o ON o.objective_id = mr.objective_id
      JOIN employee e  ON e.employee_id = o.employee_id
      LEFT JOIN employee m ON m.employee_id = e.manager_id
      LEFT JOIN department d ON d.department_id = e.department_id
      WHERE (:from_date IS NULL OR mr.review_date >= :from_date)
        AND (:to_date   IS NULL OR mr.review_date <= :to_date)
        AND (:dept_name IS NULL OR d.dept_name = :dept_name)
      GROUP BY 1,2
      HAVING COUNT(*) >= 3
      ORDER BY rating_stdev ASC;
    """).bindparams(
        bindparam("from_date", type_=Date()),
        bindparam("to_date", type_=Date()),
        bindparam("dept_name", type_=String()),
    )
    async with engine.begin() as conn:
        rows = (await conn.execute(sql, params(from_, to_, dept))).mappings().all()
    return rows

# ---------- SELF vs MANAGER ALIGNMENT ----------
@router.get("/alignment")
async def alignment(
    from_: Optional[date] = Query(None, alias="from"),
    to_:   Optional[date] = Query(None, alias="to"),
    dept:  Optional[str]  = Query(None),
    
):
    """
    Returns rows shaped for the Self vs Manager table:
    employee_id, employee, role, manager, department, self_rating, manager_rating, delta, review_date
    """
    sql = text("""
        SELECT
            e.employee_id,
            (e.first_name || ' ' || e.last_name)                              AS employee,
            COALESCE(j.job_title, '—')                                        AS role,
            COALESCE(m.first_name || ' ' || m.last_name, '—')                 AS manager,
            COALESCE(d.dept_name, '—')                                        AS department,
            sa.self_rating::numeric                                           AS self_rating,
            mr.manager_rating::numeric                                        AS manager_rating,
            (mr.manager_rating - sa.self_rating)::numeric                     AS delta,
            mr.review_date
        FROM selfassessment sa
        JOIN objective      o  ON o.objective_id = sa.objective_id
        JOIN managerreview  mr ON mr.objective_id = sa.objective_id
        JOIN employee       e  ON e.employee_id  = o.employee_id
        LEFT JOIN employee     m  ON m.employee_id  = e.manager_id
        LEFT JOIN department   d  ON d.department_id = e.department_id
        LEFT JOIN job          j  ON j.job_id        = e.job_id
        WHERE (:from_date IS NULL OR mr.review_date >= :from_date)
          AND (:to_date   IS NULL OR mr.review_date <= :to_date)
          AND (:dept_name IS NULL OR d.dept_name = :dept_name)
        ORDER BY ABS(mr.manager_rating - sa.self_rating) DESC NULLS LAST,
                 mr.review_date DESC;
    """).bindparams(
        bindparam("from_date", type_=Date()),
        bindparam("to_date",   type_=Date()),
        bindparam("dept_name", type_=String()),
    )

    async with engine.begin() as conn:
        rows = (await conn.execute(sql, params(from_, to_, dept))).mappings().all()
    return rows


# ---------- OBJECTIVES ----------
@router.get("/objectives/kpis")
async def objectives_kpis(
    from_: Optional[date] = Query(None, alias="from"),
    to_: Optional[date] = Query(None, alias="to"),
    dept: Optional[str] = Query(None),
    
):
    sql = text("""
      SELECT
        COUNT(*)::int AS total_objectives,
        SUM(CASE WHEN o.due_date < CURRENT_DATE THEN 1 ELSE 0 END)::int AS overdue,
        SUM(CASE WHEN o.due_date >= CURRENT_DATE THEN 1 ELSE 0 END)::int AS upcoming
      FROM objective o
      JOIN employee e ON e.employee_id = o.employee_id
      LEFT JOIN department d ON d.department_id = e.department_id
      WHERE (:dept_name IS NULL OR d.dept_name = :dept_name)
        AND (:from_date IS NULL OR o.due_date >= :from_date)
        AND (:to_date   IS NULL OR o.due_date <= :to_date);
    """).bindparams(
        bindparam("from_date", type_=Date()),
        bindparam("to_date", type_=Date()),
        bindparam("dept_name", type_=String()),
    )
    async with engine.begin() as conn:
        row = (await conn.execute(sql, params(from_, to_, dept))).mappings().first()

    # ✅ Always return consistent shape
    if not row:
        return {"total_objectives": 0, "overdue": 0, "upcoming": 0}
    return dict(row)

@router.get("/objectives/status")
async def objectives_status(
    from_: Optional[date] = Query(None, alias="from"),
    to_: Optional[date] = Query(None, alias="to"),
    dept: Optional[str] = Query(None),
    # temporarily disable auth for local testing
    # current_user: FastAPIUser = Depends(get_current_active_user),
):
    sql = text("""
      SELECT
        COALESCE(j.job_title, 'All') AS group_key,
        COUNT(*)::int AS count
      FROM objective o
      JOIN employee e ON e.employee_id = o.employee_id
      LEFT JOIN department d ON d.department_id = e.department_id
      LEFT JOIN job j ON j.job_id = e.job_id
      WHERE (:dept_name IS NULL OR d.dept_name = :dept_name)
        AND (:from_date IS NULL OR o.due_date >= :from_date)
        AND (:to_date   IS NULL OR o.due_date <= :to_date)
      GROUP BY 1
      ORDER BY 2 DESC;
    """).bindparams(
        bindparam("from_date", type_=Date()),
        bindparam("to_date", type_=Date()),
        bindparam("dept_name", type_=String()),
    )
    async with engine.begin() as conn:
        rows = (await conn.execute(sql, params(from_, to_, dept))).mappings().all()
    return rows


# ---------- ATTENDANCE ↔ PERFORMANCE ----------
@router.get("/attendance-correlation")
async def attendance_correlation(
    from_: Optional[date] = Query(None, alias="from"),
    to_: Optional[date] = Query(None, alias="to"),
    dept: Optional[str] = Query(None),
    current_user: FastAPIUser = Depends(get_current_active_user),
):
    # attendance rate per employee vs avg rating
    sql = text("""
      WITH att AS (
        SELECT employee_id,
               SUM(CASE WHEN status IN ('present','remote','pto') THEN 1 ELSE 0 END)::numeric
               / NULLIF(COUNT(*),0) AS attendance_rate
        FROM attendance
        WHERE (:from_date IS NULL OR check_in_at::date >= :from_date)
          AND (:to_date   IS NULL OR check_in_at::date <= :to_date)
        GROUP BY employee_id
      ),
      perf AS (
        SELECT e.employee_id, AVG(mr.manager_rating)::numeric AS avg_score
        FROM managerreview mr
        JOIN objective o ON o.objective_id = mr.objective_id
        JOIN employee e  ON e.employee_id = o.employee_id
        LEFT JOIN department d ON d.department_id = e.department_id
        WHERE (:from_date IS NULL OR mr.review_date >= :from_date)
          AND (:to_date   IS NULL OR mr.review_date <= :to_date)
          AND (:dept_name IS NULL OR d.dept_name = :dept_name)
        GROUP BY e.employee_id
      )
      SELECT e.employee_id, (e.first_name || ' ' || e.last_name) AS employee,
             att.attendance_rate, perf.avg_score
      FROM employee e
      LEFT JOIN att  ON att.employee_id = e.employee_id
      LEFT JOIN perf ON perf.employee_id = e.employee_id
      WHERE att.attendance_rate IS NOT NULL AND perf.avg_score IS NOT NULL;
    """).bindparams(
        bindparam("from_date", type_=Date()),
        bindparam("to_date", type_=Date()),
        bindparam("dept_name", type_=String()),
    )
    async with engine.begin() as conn:
        rows = (await conn.execute(sql, params(from_, to_, dept))).mappings().all()
    return rows

# ---------- COMPENSATION vs PERFORMANCE ----------
@router.get("/compensation")
async def compensation(
    from_: Optional[date] = Query(None, alias="from"),
    to_: Optional[date] = Query(None, alias="to"),
    dept: Optional[str] = Query(None),
    
):
    sql = text("""
      SELECT e.employee_id,
             (e.first_name || ' ' || e.last_name) AS employee,
             s.amount AS salary,
             AVG(mr.manager_rating)::numeric AS avg_score,
             COALESCE(j.job_title,'') AS job_title
      FROM employee e
      LEFT JOIN salary s ON s.employee_id = e.employee_id
      LEFT JOIN objective o ON o.employee_id = e.employee_id
      LEFT JOIN managerreview mr ON mr.objective_id = o.objective_id
      LEFT JOIN department d ON d.department_id = e.department_id
      LEFT JOIN job j ON j.job_id = e.job_id
      WHERE (:from_date IS NULL OR mr.review_date >= :from_date)
        AND (:to_date   IS NULL OR mr.review_date <= :to_date)
        AND (:dept_name IS NULL OR d.dept_name = :dept_name)
      GROUP BY e.employee_id, s.amount, j.job_title
      ORDER BY s.amount DESC NULLS LAST;
    """).bindparams(
        bindparam("from_date", type_=Date()),
        bindparam("to_date", type_=Date()),
        bindparam("dept_name", type_=String()),
    )
    async with engine.begin() as conn:
        rows = (await conn.execute(sql, params(from_, to_, dept))).mappings().all()
    return rows

# ---------- OPS (pipeline/throughput) ----------
@router.get("/ops")
async def ops(
    from_: Optional[date] = Query(None, alias="from"),
    to_: Optional[date] = Query(None, alias="to"),
    dept: Optional[str] = Query(None),
    
):
    sql = text("""
      SELECT
        TO_CHAR(mr.review_date, 'YYYY-MM') AS period,
        COUNT(*)::int AS reviews_done
      FROM managerreview mr
      JOIN objective o ON o.objective_id = mr.objective_id
      JOIN employee e ON e.employee_id = o.employee_id
      LEFT JOIN department d ON d.department_id = e.department_id
      WHERE (:from_date IS NULL OR mr.review_date >= :from_date)
        AND (:to_date   IS NULL OR mr.review_date <= :to_date)
        AND (:dept_name IS NULL OR d.dept_name = :dept_name)
      GROUP BY 1
      ORDER BY 1;
    """).bindparams(
        bindparam("from_date", type_=Date()),
        bindparam("to_date", type_=Date()),
        bindparam("dept_name", type_=String()),
    )
    async with engine.begin() as conn:
        rows = (await conn.execute(sql, params(from_, to_, dept))).mappings().all()
    return rows
