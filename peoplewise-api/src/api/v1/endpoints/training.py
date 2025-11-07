from typing import List, Optional

from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select, text

from src.db.database import get_db
from src.core.deps import get_current_active_user
from src.models.fastapi_user import FastAPIUser

router = APIRouter(prefix="/training", tags=["Training V1"]) 


@router.get("/courses")
async def list_courses(db: AsyncSession = Depends(get_db), current_user: FastAPIUser = Depends(get_current_active_user)):
    """Return all courses."""
    stmt = text("SELECT course_id, title, category, hours, cost FROM course")
    try:
        res = await db.execute(stmt)
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    rows = res.fetchall()
    items = []
    for r in rows:
        # r may be a tuple; try mapping by position
        items.append({
            "course_id": r[0],
            "title": r[1],
            "category": r[2],
            "hours": float(r[3]) if r[3] is not None else None,
            "cost": float(r[4]) if r[4] is not None else None,
        })
    return items


@router.get("/enrollments/{employee_id}")
async def list_enrollments(employee_id: int, db: AsyncSession = Depends(get_db), current_user: FastAPIUser = Depends(get_current_active_user)):
    """Return enrollments for an employee joined with course metadata."""
    # Use a raw select joining course_enrollment -> course
    stmt = text(
        "SELECT ce.course_id, ce.employee_id, ce.enrolled_at, ce.completed_at, ce.result, "
        "c.title, c.category, c.hours, c.cost "
        "FROM course_enrollment ce JOIN course c ON c.course_id = ce.course_id "
        "WHERE ce.employee_id = :eid"
    )
    try:
        res = await db.execute(stmt, {"eid": employee_id})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    rows = res.fetchall()
    items = []
    for r in rows:
        items.append({
            "course_id": r[0],
            "employee_id": r[1],
            "enrolled_at": r[2].isoformat() if r[2] is not None else None,
            "completed_at": r[3].isoformat() if r[3] is not None else None,
            "result": r[4],
            "title": r[5],
            "category": r[6],
            "hours": float(r[7]) if r[7] is not None else None,
            "cost": float(r[8]) if r[8] is not None else None,
        })
    return items


@router.get("/enrollments")
async def list_enrollments_by_query(employee_id: Optional[int] = Query(None), db: AsyncSession = Depends(get_db), current_user: FastAPIUser = Depends(get_current_active_user)):
    """Return enrollments for an employee using a query parameter (employee_id).
    Keeps parity with other endpoints which accept employee_id as a query parameter.
    If employee_id is None an empty list is returned.
    """
    if employee_id is None:
        return []
    # Reuse the same SQL as the path-based endpoint
    stmt = text(
        "SELECT ce.course_id, ce.employee_id, ce.enrolled_at, ce.completed_at, ce.result, "
        "c.title, c.category, c.hours, c.cost "
        "FROM course_enrollment ce JOIN course c ON c.course_id = ce.course_id "
        "WHERE ce.employee_id = :eid"
    )
    try:
        res = await db.execute(stmt, {"eid": employee_id})
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    rows = res.fetchall()
    items = []
    for r in rows:
        items.append({
            "course_id": r[0],
            "employee_id": r[1],
            "enrolled_at": r[2].isoformat() if r[2] is not None else None,
            "completed_at": r[3].isoformat() if r[3] is not None else None,
            "result": r[4],
            "title": r[5],
            "category": r[6],
            "hours": float(r[7]) if r[7] is not None else None,
            "cost": float(r[8]) if r[8] is not None else None,
        })
    return items
