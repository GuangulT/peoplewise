# src/schemas/manager.py
from pydantic import BaseModel
from typing import List, Optional
from datetime import date

class ManagerKPI(BaseModel):
    headcount: Optional[int]
    open_roles: Optional[int]
    avg_perf_score: Optional[float]
    objectives_on_track_pct: Optional[float]
    leave_conflicts_14d: Optional[int]

class ManagerTeamMember(BaseModel):
    employee_id: int
    first_name: str
    last_name: str
    job_title: Optional[str]
    dept_name: Optional[str]
    last_score: Optional[float]
    objective_status: Optional[str]
    hire_date: Optional[date]

class ManagerDashboardResponse(BaseModel):
    success: bool
    manager_id: int
    kpis: ManagerKPI
    team: List[ManagerTeamMember]
