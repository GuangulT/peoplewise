# src/api/v1/endpoints/performance_management.py
from __future__ import annotations

from datetime import date
from typing import Optional
from sqlalchemy import Integer
from fastapi import APIRouter, Query, Depends
from sqlalchemy import String, Date, bindparam, text
from sqlalchemy.ext.asyncio import create_async_engine

from src.core.config import settings

from src.models.fastapi_user import FastAPIUser

router = APIRouter(prefix="/performance", tags=["Performance V1"])

# Lightweight engine just for these read endpoints
engine = create_async_engine(
    settings.DATABASE_URL,
    echo=False,
    pool_pre_ping=True,
    future=True,
)

def _params(from_: Optional[date], to_: Optional[date], dept: Optional[str], extra: dict | None = None):
    p = {
        "from_date": from_,
        "to_date": to_,
        "dept_name": dept,
    }
    if extra:
        p.update(extra)
    return p

# ---------- SUMMARY ----------
@router.get("/summary")
async def get_summary(
    from_: Optional[date] = Query(None, alias="from"),
    to_: Optional[date] = Query(None, alias="to"),
    dept: Optional[str] = Query(None, description="Department name (exact match)"),
):
    """
    Summary cards:
      - employeesReviewed: distinct employees with a manager review in window/department
      - avgScore: average manager_rating in window/department
      - overdue: objectives past due with no manager review (filtered by department)
      - promotions: compensation reviews with a positive raise in window/department
    """
    sql = text("""
        SELECT
          /* Employees reviewed */
          (
            SELECT COUNT(DISTINCT o.employee_id)
            FROM managerreview mr
            JOIN objective o ON o.objective_id = mr.objective_id
            JOIN employee e  ON e.employee_id = o.employee_id
            LEFT JOIN department d ON d.department_id = e.department_id
            WHERE (:from_date IS NULL OR mr.review_date >= :from_date)
              AND (:to_date   IS NULL OR mr.review_date <= :to_date)
              AND (:dept_name IS NULL OR d.dept_name = :dept_name)
          ) AS employees_reviewed,

          /* Average score */
          (
            SELECT ROUND(AVG(mr.manager_rating)::numeric, 2)
            FROM managerreview mr
            JOIN objective o ON o.objective_id = mr.objective_id
            JOIN employee e  ON e.employee_id = o.employee_id
            LEFT JOIN department d ON d.department_id = e.department_id
            WHERE (:from_date IS NULL OR mr.review_date >= :from_date)
              AND (:to_date   IS NULL OR mr.review_date <= :to_date)
              AND (:dept_name IS NULL OR d.dept_name = :dept_name)
          ) AS avg_score,

          /* Overdue objectives (no manager review yet) */
          (
            SELECT COUNT(*)
            FROM objective o
            JOIN employee e  ON e.employee_id = o.employee_id
            LEFT JOIN department d ON d.department_id = e.department_id
            LEFT JOIN managerreview mr ON mr.objective_id = o.objective_id
            WHERE o.due_date < CURRENT_DATE
              AND mr.objective_id IS NULL
              AND (:dept_name IS NULL OR d.dept_name = :dept_name)
          ) AS overdue,

          /* Promotions (compensation reviews with a raise) */
          (
            SELECT COUNT(*)
            FROM compensationreview cr
            JOIN employee e  ON e.employee_id = cr.employee_id
            LEFT JOIN department d ON d.department_id = e.department_id
            WHERE cr.raise_amount IS NOT NULL AND cr.raise_amount > 0
              AND (:from_date IS NULL OR cr.review_date >= :from_date)
              AND (:to_date   IS NULL OR cr.review_date <= :to_date)
              AND (:dept_name IS NULL OR d.dept_name = :dept_name)
          ) AS promotions
    """).bindparams(
        bindparam("from_date", type_=Date()),
        bindparam("to_date", type_=Date()),
        bindparam("dept_name", type_=String()),
    )

    params = {"from_date": from_, "to_date": to_, "dept_name": dept}
    async with engine.begin() as conn:
        row = (await conn.execute(sql, params)).mappings().first()

    return {
        "cycle": (
            f"{from_} → {to_}" if from_ and to_ else
            (f"Since {from_}" if from_ else ("Until " + str(to_) if to_ else "All Time"))
        ),
        "employeesReviewed": int(row["employees_reviewed"] or 0),
        "avgScore": float(row["avg_score"]) if row["avg_score"] is not None else 0.0,
        "overdue": int(row["overdue"] or 0),
        "promotions": int(row["promotions"] or 0),
    }


# ---------- DISTRIBUTION (10-point) ----------
@router.get("/distribution")
async def get_distribution(
    from_: Optional[date] = Query(None, alias="from"),
    to_: Optional[date] = Query(None, alias="to"),
    dept: Optional[str] = Query(None),
):
    """
    Rating buckets from manager reviews on a 10-point scale.
    Buckets: <6.0, 6.0-6.9, 7.0-7.9, 8.0-8.9, 9.0-10.0
    """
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
          SELECT
            CASE
              WHEN score < 6.0 THEN '<6.0'
              WHEN score < 7.0 THEN '6.0-6.9'
              WHEN score < 8.0 THEN '7.0-7.9'
              WHEN score < 9.0 THEN '8.0-8.9'
              ELSE '9.0-10.0'
            END AS bucket
          FROM base
        )
        SELECT bucket, COUNT(*) AS count
        FROM bins
        GROUP BY bucket
        ORDER BY CASE bucket
          WHEN '<6.0'    THEN 1
          WHEN '6.0-6.9' THEN 2
          WHEN '7.0-7.9' THEN 3
          WHEN '8.0-8.9' THEN 4
          WHEN '9.0-10.0' THEN 5
        END;
    """).bindparams(
        bindparam("from_date", type_=Date()),
        bindparam("to_date", type_=Date()),
        bindparam("dept_name", type_=String()),
    )

    params = {"from_date": from_, "to_date": to_, "dept_name": dept}
    async with engine.begin() as conn:
        rows = (await conn.execute(sql, params)).mappings().all()

    return [{"bucket": r["bucket"], "count": int(r["count"])} for r in rows]

# ---------- TRENDS (monthly) ----------
@router.get("/trends")
async def get_trends(
    from_: Optional[date] = Query(None, alias="from"),
    to_: Optional[date] = Query(None, alias="to"),
    dept: Optional[str] = Query(None),
):
    """
    Monthly average of manager ratings. Uses typed params to avoid
    asyncpg 'AmbiguousParameterError' when filters are NULL.
    """
    sql = text("""
        SELECT
          to_char(date_trunc('month', mr.review_date), 'YYYY-MM') AS month,
          ROUND(AVG(mr.manager_rating)::numeric, 2) AS avg
        FROM managerreview mr
        JOIN objective o ON o.objective_id = mr.objective_id
        JOIN employee e  ON e.employee_id = o.employee_id
        LEFT JOIN department d ON d.department_id = e.department_id
        WHERE (mr.review_date >= COALESCE(:from_date, mr.review_date))
          AND (mr.review_date <= COALESCE(:to_date,   mr.review_date))
          AND (:dept_name IS NULL OR d.dept_name = :dept_name)
        GROUP BY 1
        ORDER BY 1;
    """).bindparams(
        bindparam("from_date", type_=Date()),
        bindparam("to_date", type_=Date()),
        bindparam("dept_name", type_=String()),
    )

    params = {"from_date": from_, "to_date": to_, "dept_name": dept}
    async with engine.begin() as conn:
        rows = (await conn.execute(sql, params)).mappings().all()

    return [{"month": r["month"], "avg": float(r["avg"])} for r in rows]
# ---------- REVIEWS (with role, manager, and department) ----------
@router.get("/reviews")
async def get_reviews(
    from_: Optional[date] = Query(None, alias="from"),
    to_: Optional[date] = Query(None, alias="to"),
    dept: Optional[str] = Query(None),
    page: int = Query(1, ge=1),
    size: int = Query(20, ge=1, le=200),
):
    """
    Latest manager review per employee, including:
      - employee name & role
      - manager full name
      - department name
    Supports optional date & department filters and pagination.
    """
    offset = (page - 1) * size

    list_sql = text("""
        WITH base AS (
          SELECT
            o.employee_id,
            mr.manager_review_id AS id,
            mr.review_date,
            mr.manager_rating     AS score,
            ROW_NUMBER() OVER (
              PARTITION BY o.employee_id
              ORDER BY mr.review_date DESC, mr.manager_review_id DESC
            ) AS rn
          FROM managerreview mr
          JOIN objective  o ON o.objective_id = mr.objective_id
          JOIN employee   e ON e.employee_id  = o.employee_id
          LEFT JOIN department d ON d.department_id = e.department_id
          WHERE (:from_date IS NULL OR mr.review_date >= :from_date)
            AND (:to_date   IS NULL OR mr.review_date <= :to_date)
            AND (:dept_name IS NULL OR d.dept_name = :dept_name)
        )
    SELECT
  b.id,
  e.employee_id,
  (e.first_name || ' ' || e.last_name)        AS employee,
  j.job_title                                  AS role,
  COALESCE(m.first_name || ' ' || m.last_name, '') AS manager,
  COALESCE(d2.dept_name, '')                   AS department,
  ROUND(b.score::numeric, 2)                   AS score,
  'Submitted'::text                            AS status,
  b.review_date                                AS last_review
FROM base b
JOIN employee e        ON e.employee_id = b.employee_id
LEFT JOIN job j        ON j.job_id      = e.job_id
LEFT JOIN employee m   ON m.employee_id = e.manager_id
LEFT JOIN department d2 ON d2.department_id = e.department_id
WHERE b.rn = 1
ORDER BY e.last_name, e.first_name
LIMIT :limit OFFSET :offset;
    """).bindparams(
        bindparam("from_date", type_=Date()),
        bindparam("to_date",   type_=Date()),
        bindparam("dept_name", type_=String()),
    )

    count_sql = text("""
        SELECT COUNT(*) FROM (
          SELECT DISTINCT o.employee_id
          FROM managerreview mr
          JOIN objective  o ON o.objective_id = mr.objective_id
          JOIN employee   e ON e.employee_id  = o.employee_id
          LEFT JOIN department d ON d.department_id = e.department_id
          WHERE (:from_date IS NULL OR mr.review_date >= :from_date)
            AND (:to_date   IS NULL OR mr.review_date <= :to_date)
            AND (:dept_name IS NULL OR d.dept_name = :dept_name)
        ) x;
    """).bindparams(
        bindparam("from_date", type_=Date()),
        bindparam("to_date",   type_=Date()),
        bindparam("dept_name", type_=String()),
    )

    params = {
        "from_date": from_,
        "to_date": to_,
        "dept_name": dept,
        "limit": size,
        "offset": offset,
    }

    async with engine.begin() as conn:
        rows  = (await conn.execute(list_sql, params)).mappings().all()
        total = (await conn.execute(count_sql, params)).scalar_one()

    items = []
    for r in rows:
        items.append({
            "id": int(r["id"]),
            "employee_id": int(r["employee_id"]),
            "employee": r["employee"],
            "role": r["role"] or "",
            "manager": r["manager"] or "",
            "department": r["department"] or "",  
            "score": float(r["score"]) if r["score"] is not None else None,
            "status": "Submitted",
            "lastReview": r["last_review"].isoformat()[:10] if r["last_review"] else None,
        })

    return {"items": items, "total": int(total or 0), "page": page, "size": size}

@router.get("/employee/{employee_id}/review-details")
async def review_details(employee_id: int):
    async with engine.begin() as conn:
        objs = (await conn.execute(text("""
            SELECT objective_text AS text, due_date
            FROM objective WHERE employee_id=:id
            ORDER BY COALESCE(due_date, '9999-12-31')
        """), {"id": employee_id})).mappings().all()

        selfs = (await conn.execute(text("""
            SELECT o.objective_text AS objective, sa.self_rating AS rating, sa.submission_date AS date
            FROM selfassessment sa
            JOIN objective o ON o.objective_id = sa.objective_id
            WHERE o.employee_id=:id
            ORDER BY sa.submission_date DESC
        """), {"id": employee_id})).mappings().all()

        mgrs = (await conn.execute(text("""
            SELECT o.objective_text AS objective, mr.manager_rating AS rating, mr.review_date AS date
            FROM managerreview mr
            JOIN objective o ON o.objective_id = mr.objective_id
            WHERE o.employee_id=:id
            ORDER BY mr.review_date DESC
        """), {"id": employee_id})).mappings().all()

        scores = (await conn.execute(text("""
            SELECT review_year AS year, score
            FROM performancescore
            WHERE employee_id=:id
            ORDER BY review_year DESC
        """), {"id": employee_id})).mappings().all()

    return {
        "objectives": [dict(r) for r in objs],
        "selfAssessments": [dict(r) for r in selfs],
        "managerReviews": [dict(r) for r in mgrs],
        "scores": [dict(r) for r in scores],
    }
# ---------- MANAGER: KPIs ----------
@router.get("/manager/kpis")
async def manager_kpis(
    from_: Optional[date] = Query(None, alias="from"),
    to_: Optional[date]   = Query(None, alias="to"),
    dept: Optional[str]   = Query(None),
):
    """
    KPIs for Manager dashboard, using the latest manager review per employee
    within the optional date window and department filter.
    """
    sql = text("""
        WITH base AS (
          SELECT
            e.employee_id,
            e.manager_id,
            mr.manager_rating AS score,
            mr.review_date,
            ROW_NUMBER() OVER (
              PARTITION BY e.employee_id
              ORDER BY mr.review_date DESC, mr.manager_review_id DESC
            ) AS rn
          FROM managerreview mr
          JOIN objective o ON o.objective_id = mr.objective_id
          JOIN employee  e ON e.employee_id  = o.employee_id
          LEFT JOIN department d ON d.department_id = e.department_id
          WHERE (:from_date IS NULL OR mr.review_date >= :from_date)
            AND (:to_date   IS NULL OR mr.review_date <= :to_date)
            AND (:dept_name IS NULL OR d.dept_name = :dept_name)
        ),
        latest AS (
          SELECT * FROM base WHERE rn = 1
        )
        SELECT
          /* distinct managers who actually have at least one reviewed person */
          COUNT(DISTINCT manager_id) FILTER (WHERE manager_id IS NOT NULL) AS managers,
          COUNT(*) AS reviewed_people,
          ROUND(AVG(score)::numeric, 2) AS overall_avg,
          COALESCE(
            ROUND(100.0 * SUM(CASE WHEN score >= 8.0 THEN 1 ELSE 0 END) / NULLIF(COUNT(*), 0), 2),
            0.0
          ) AS high_rate
        FROM latest;
    """).bindparams(
        bindparam("from_date", type_=Date()),
        bindparam("to_date",   type_=Date()),
        bindparam("dept_name", type_=String()),
    )

    params = {"from_date": from_, "to_date": to_, "dept_name": dept}
    async with engine.begin() as conn:
        row = (await conn.execute(sql, params)).mappings().first() or {}

    return {
        "managers": int(row.get("managers") or 0),
        "reviewedPeople": int(row.get("reviewed_people") or 0),
        "overallAvg": float(row["overall_avg"]) if row.get("overall_avg") is not None else None,
        "highRate": float(row.get("high_rate") or 0.0),
    }


# ---------- MANAGER: Avg by manager with σ ----------
@router.get("/manager/avg-by-manager")
async def manager_avg_by_manager(
    from_: Optional[date] = Query(None, alias="from"),
    to_: Optional[date]   = Query(None, alias="to"),
    dept: Optional[str]   = Query(None),
):
    """
    Average score and stddev (σ) by manager, using latest manager review per employee.
    """
    sql = text("""
        WITH base AS (
          SELECT
            e.employee_id,
            e.manager_id,
            (COALESCE(m.first_name,'') || ' ' || COALESCE(m.last_name,''))::text AS manager_name,
            mr.manager_rating AS score,
            mr.review_date,
            ROW_NUMBER() OVER (
              PARTITION BY e.employee_id
              ORDER BY mr.review_date DESC, mr.manager_review_id DESC
            ) AS rn
          FROM managerreview mr
          JOIN objective o ON o.objective_id = mr.objective_id
          JOIN employee  e ON e.employee_id  = o.employee_id
          LEFT JOIN employee m ON m.employee_id = e.manager_id
          LEFT JOIN department d ON d.department_id = e.department_id
          WHERE (:from_date IS NULL OR mr.review_date >= :from_date)
            AND (:to_date   IS NULL OR mr.review_date <= :to_date)
            AND (:dept_name IS NULL OR d.dept_name = :dept_name)
        ),
        latest AS (
          SELECT * FROM base WHERE rn = 1
        )
        SELECT
          TRIM(manager_name) AS manager,
          COUNT(*)           AS n,
          ROUND(AVG(score)::numeric, 2)                        AS avg,
          ROUND(stddev_samp(score)::numeric, 2)                AS sd
        FROM latest
        WHERE manager_name IS NOT NULL AND TRIM(manager_name) <> ''
        GROUP BY TRIM(manager_name)
        ORDER BY AVG(score) DESC, TRIM(manager_name);
    """).bindparams(
        bindparam("from_date", type_=Date()),
        bindparam("to_date",   type_=Date()),
        bindparam("dept_name", type_=String()),
    )

    params = {"from_date": from_, "to_date": to_, "dept_name": dept}
    async with engine.begin() as conn:
        rows = (await conn.execute(sql, params)).mappings().all()

    return [
        {
            "manager": r["manager"],
            "n": int(r["n"] or 0),
            "avg": float(r["avg"]) if r["avg"] is not None else None,
            "sd": float(r["sd"]) if r["sd"] is not None else 0.0,
        }
        for r in rows
    ]


# ---------- MANAGER: Bubbles (team size vs avg, bubble = % >= 8) ----------
@router.get("/manager/bubbles")
async def manager_bubbles(
    from_: Optional[date] = Query(None, alias="from"),
    to_: Optional[date]   = Query(None, alias="to"),
    dept: Optional[str]   = Query(None),
):
    """
    Bubble points per manager:
      - team  = number of people with a latest review
      - avg   = average score
      - highPct = % with score >= 8.0
    """
    sql = text("""
        WITH base AS (
          SELECT
            e.employee_id,
            e.manager_id,
            (COALESCE(m.first_name,'') || ' ' || COALESCE(m.last_name,''))::text AS manager_name,
            mr.manager_rating AS score,
            mr.review_date,
            ROW_NUMBER() OVER (
              PARTITION BY e.employee_id
              ORDER BY mr.review_date DESC, mr.manager_review_id DESC
            ) AS rn
          FROM managerreview mr
          JOIN objective o ON o.objective_id = mr.objective_id
          JOIN employee  e ON e.employee_id  = o.employee_id
          LEFT JOIN employee m ON m.employee_id = e.manager_id
          LEFT JOIN department d ON d.department_id = e.department_id
          WHERE (:from_date IS NULL OR mr.review_date >= :from_date)
            AND (:to_date   IS NULL OR mr.review_date <= :to_date)
            AND (:dept_name IS NULL OR d.dept_name = :dept_name)
        ),
        latest AS (
          SELECT * FROM base WHERE rn = 1
        )
        SELECT
          TRIM(manager_name) AS manager,
          COUNT(*)           AS team,
          ROUND(AVG(score)::numeric, 2) AS avg,
          COALESCE(
            ROUND(100.0 * SUM(CASE WHEN score >= 8.0 THEN 1 ELSE 0 END) / NULLIF(COUNT(*),0), 2),
            0.0
          ) AS high_pct
        FROM latest
        WHERE manager_name IS NOT NULL AND TRIM(manager_name) <> ''
        GROUP BY TRIM(manager_name)
        ORDER BY team DESC, avg DESC;
    """).bindparams(
        bindparam("from_date", type_=Date()),
        bindparam("to_date",   type_=Date()),
        bindparam("dept_name", type_=String()),
    )

    params = {"from_date": from_, "to_date": to_, "dept_name": dept}
    async with engine.begin() as conn:
        rows = (await conn.execute(sql, params)).mappings().all()

    return [
        {
            "manager": r["manager"],
            "team": int(r["team"] or 0),
            "avg": float(r["avg"]) if r["avg"] is not None else None,
            "highPct": float(r["high_pct"] or 0.0),
        }
        for r in rows
    ]


# ---------- SKILLS: GAPS ----------
@router.get("/skills/gaps")
async def skills_gaps(
    from_: Optional[date] = Query(None, alias="from"),   # accepted but unused (no date col)
    to_: Optional[date]   = Query(None, alias="to"),     # accepted but unused
    dept: Optional[str]   = Query(None),
    
):
    """
    Returns: [{ skill, gap, count }]
    - gap = average of stored `gap_level` per skill.
    - Filters by department name if provided.
    - `from`/`to` are ignored (skillgap has no date column).
    """
    sql = text("""
        SELECT
          sg.skill_name AS skill,
          AVG(sg.gap_level)::numeric(10,2) AS gap,
          COUNT(*)::int AS count
        FROM skillgap sg
        JOIN employee e        ON e.employee_id = sg.employee_id
        LEFT JOIN department d ON d.department_id = e.department_id
        WHERE (:dept_name IS NULL OR d.dept_name = :dept_name)
        GROUP BY 1
        ORDER BY 2 DESC, 1 ASC;
    """).bindparams(
        bindparam("dept_name", type_=String()),
    )
    async with engine.begin() as conn:
        rows = (await conn.execute(sql, {"dept_name": dept})).mappings().all()
    return rows

from fastapi import HTTPException

@router.get("/skills/trend")
async def skills_trend(
    skill: str = Query(..., min_length=1),
    from_: Optional[date] = Query(None, alias="from"),
    to_: Optional[date]   = Query(None, alias="to"),
    dept: Optional[str]   = Query(None),
    
):
    """
    Intended: monthly trend of avg gap for a skill.
    But `skillgap` has no date column; cannot compute time series.
    """
    raise HTTPException(
        status_code=400,
        detail="Cannot compute trend: table 'skillgap' has no date column. "
               "Add a DATE/TIMESTAMP column (e.g., observed_at) to support time-based trends."
    )
@router.get("/skills/trend")
async def skills_trend_lenient(
    skill: str = Query(..., min_length=1),
    from_: Optional[date] = Query(None, alias="from"),  # ignored
    to_: Optional[date]   = Query(None, alias="to"),    # ignored
    dept: Optional[str]   = Query(None),
   
):
    """
    Fallback: return a single point {month:'All', avg_gap:<overall>}
    so front-end charts render something.
    """
    sql = text("""
        SELECT
          AVG(sg.gap_level)::numeric(10,2) AS avg_gap
        FROM skillgap sg
        JOIN employee e        ON e.employee_id = sg.employee_id
        LEFT JOIN department d ON d.department_id = e.department_id
        WHERE sg.skill_name = :skill_name
          AND (:dept_name IS NULL OR d.dept_name = :dept_name);
    """).bindparams(
        bindparam("skill_name", type_=String()),
        bindparam("dept_name", type_=String()),
    )
    async with engine.begin() as conn:
        row = (await conn.execute(sql, {"skill_name": skill, "dept_name": dept})).mappings().first()
    avg_gap = row["avg_gap"] if row and row["avg_gap"] is not None else None
    return ([] if avg_gap is None else [{"month": "All", "avg_gap": avg_gap}])
# ---------- SKILLS: PER-EMPLOYEE ----------
@router.get("/skills/employee/{employee_id}")
async def skills_employee(
    employee_id: int,
    
):
    """
    Returns:
    {
      "gaps": [{ skill, gap, comments }],
      "recommendations": []  # (stub for now)
    }
    """
    sql = text("""
        SELECT
          sg.skill_name AS skill,
          sg.gap_level  AS gap,
          sg.comments   AS comments
        FROM skillgap sg
        WHERE sg.employee_id = :emp_id
        ORDER BY 2 DESC, 1 ASC;
    """).bindparams(
        bindparam("emp_id", type_=Integer()),
    )
    async with engine.begin() as conn:
        rows = (await conn.execute(sql, {"emp_id": employee_id})).mappings().all()

    # If you later add a courses table → build real recommendations here.
    return {"gaps": rows, "recommendations": []}
# ---------- SKILLS: GAPS ----------
@router.get("/skills/gaps")
async def skills_gaps(
    from_: Optional[date] = Query(None, alias="from"),   # accepted, unused (no historical filter needed here)
    to_: Optional[date]   = Query(None, alias="to"),
    dept: Optional[str]   = Query(None, alias="dept"),
   
):
    sql = text("""
        SELECT
          sg.skill_name AS skill,
          AVG(sg.gap_level)::numeric(10,2) AS gap,
          COUNT(*)::int AS count
        FROM skillgap sg
        JOIN employee e        ON e.employee_id = sg.employee_id
        LEFT JOIN department d ON d.department_id = e.department_id
        WHERE (:dept_name IS NULL OR d.dept_name = :dept_name)
        GROUP BY 1
        ORDER BY 2 DESC, 1 ASC;
    """).bindparams(bindparam("dept_name", type_=String()))
    async with engine.begin() as conn:
        rows = (await conn.execute(sql, {"dept_name": dept})).mappings().all()
    return rows

# ---------- SKILLS: GAPS ----------
@router.get("/skills/gaps")
async def skills_gaps(
    from_: Optional[date] = Query(None, alias="from"),   # accepted, unused (no historical filter needed here)
    to_: Optional[date]   = Query(None, alias="to"),
    dept: Optional[str]   = Query(None, alias="dept"),
    
):
    sql = text("""
        SELECT
          sg.skill_name AS skill,
          AVG(sg.gap_level)::numeric(10,2) AS gap,
          COUNT(*)::int AS count
        FROM skillgap sg
        JOIN employee e        ON e.employee_id = sg.employee_id
        LEFT JOIN department d ON d.department_id = e.department_id
        WHERE (:dept_name IS NULL OR d.dept_name = :dept_name)
        GROUP BY 1
        ORDER BY 2 DESC, 1 ASC;
    """).bindparams(bindparam("dept_name", type_=String()))
    async with engine.begin() as conn:
        rows = (await conn.execute(sql, {"dept_name": dept})).mappings().all()
    return rows
# ---------- SKILLS: HEATMAP ----------
@router.get("/skills/heatmap")
async def skills_heatmap(
    from_: Optional[date] = Query(None, alias="from"),
    to_: Optional[date]   = Query(None, alias="to"),
    dept: Optional[str]   = Query(None, alias="dept"),
    
):
    sql = text("""
        SELECT
          COALESCE(d.dept_name, 'Unassigned') AS department,
          sg.skill_name AS skill,
          AVG(sg.gap_level)::numeric(10,2) AS avg_gap
        FROM skillgap sg
        JOIN employee e        ON e.employee_id = sg.employee_id
        LEFT JOIN department d ON d.department_id = e.department_id
        WHERE (:dept_name IS NULL OR d.dept_name = :dept_name)
        GROUP BY 1, 2
        ORDER BY 3 DESC, 1 ASC, 2 ASC;
    """).bindparams(bindparam("dept_name", type_=String()))
    async with engine.begin() as conn:
        rows = (await conn.execute(sql, {"dept_name": dept})).mappings().all()
    return rows

# ---------- SKILLS: TREND (monthly) ----------
@router.get("/skills/trend")
async def skills_trend(
    skill: str = Query(..., min_length=1),
    from_: Optional[date] = Query(None, alias="from"),
    to_: Optional[date]   = Query(None, alias="to"),
    dept: Optional[str]   = Query(None, alias="dept"),
    
):
    sql = text("""
        SELECT
          date_trunc('month', sg.observed_at)::date AS month,
          AVG(sg.gap_level)::numeric(10,2)         AS avg_gap
        FROM skillgap sg
        JOIN employee e        ON e.employee_id = sg.employee_id
        LEFT JOIN department d ON d.department_id = e.department_id
        WHERE sg.skill_name = :skill_name
          AND (:dept_name IS NULL OR d.dept_name = :dept_name)
          AND (:from_date IS NULL OR sg.observed_at >= :from_date)
          AND (:to_date   IS NULL OR sg.observed_at <= :to_date)
        GROUP BY 1
        ORDER BY 1;
    """).bindparams(
        bindparam("skill_name", type_=String()),
        bindparam("dept_name",  type_=String()),
        bindparam("from_date",  type_=Date()),
        bindparam("to_date",    type_=Date()),
    )
    params = {"skill_name": skill, "dept_name": dept, "from_date": from_, "to_date": to_}
    async with engine.begin() as conn:
        rows = (await conn.execute(sql, params)).mappings().all()
    return rows


# ---------- SKILLS: PER-EMPLOYEE ----------
@router.get("/skills/employee/{employee_id}")
async def skills_employee(
    employee_id: int,
    
):
    """
    Returns:
    {
      "gaps": [{ skill, gap, comments }],
      "recommendations": []   # stub
    }
    """
    sql = text("""
        SELECT
          sg.skill_name AS skill,
          sg.gap_level  AS gap,
          sg.comments   AS comments
        FROM skillgap sg
        WHERE sg.employee_id = :emp_id
        ORDER BY 2 DESC, 1 ASC;
    """).bindparams(bindparam("emp_id", type_=Integer()))
    async with engine.begin() as conn:
        rows = (await conn.execute(sql, {"emp_id": employee_id})).mappings().all()
    return {"gaps": rows, "recommendations": []}
