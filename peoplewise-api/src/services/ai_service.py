# src/services/ai_service.py
from __future__ import annotations

from datetime import date
from typing import Any, Dict, List, Optional, Tuple

from fastapi import HTTPException, status
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import text
from pydantic import BaseModel
import structlog
import json
import re

from src.core.config import settings

# Optional OpenAI support (graceful fallback if missing)
try:
    from openai import AsyncOpenAI  # type: ignore
except Exception:  # pragma: no cover
    AsyncOpenAI = None  # type: ignore

log = structlog.get_logger(__name__)

# ---------- OpenAI client (lazy singleton) ----------
_openai_client: Optional["AsyncOpenAI"] = None

def _openai() -> "AsyncOpenAI":
    """Create a singleton AsyncOpenAI client from settings.OPENAI_API_KEY."""
    global _openai_client
    if AsyncOpenAI is None:
        raise RuntimeError("openai package not installed")
    if _openai_client is None:
        if not getattr(settings, "OPENAI_API_KEY", None):
            raise RuntimeError("OPENAI_API_KEY is not set")
        _openai_client = AsyncOpenAI(api_key=settings.OPENAI_API_KEY)
    return _openai_client

def _try_load_json(s: str) -> dict:
    """
    Try to parse JSON returned by the model, with a few repairs:
    - Trim code fences
    - Remove trailing commas
    - Fallback to extracting {...} via regex
    """
    if not s:
        return {}
    s = s.strip()
    # remove ```json fences
    if s.startswith("```"):
        s = re.sub(r"^```(?:json)?\s*|\s*```$", "", s, flags=re.IGNORECASE)
    # minimal trailing comma fix
    s = re.sub(r",(\s*[}\]])", r"\1", s)
    try:
        return json.loads(s)
    except Exception:
        # grab the largest {...} block
        m = re.search(r"\{[\s\S]*\}\s*$", s)
        if m:
            try:
                return json.loads(re.sub(r",(\s*[}\]])", r"\1", m.group(0)))
            except Exception:
                pass
    return {}

async def _chat_json(messages: list[dict], model: str, temperature: float = 0.3, max_tokens: int = 800) -> dict:
    """
    Prefer OpenAI's JSON mode if available; else instruct strictly and repair.
    If model or key missing, returns {} so caller can fallback.
    """
    if not getattr(settings, "OPENAI_API_KEY", None) or not model or AsyncOpenAI is None:
        return {}

    client = _openai()
    try:
        resp = await client.chat.completions.create(
            model=model,
            temperature=temperature,
            messages=messages,
            response_format={"type": "json_object"},
            max_tokens=max_tokens,
        )
        content = resp.choices[0].message.content or ""
        data = _try_load_json(content)
        if data:
            return data
    except Exception:
        # fall back to instruction-only JSON
        pass

    messages2 = [
        {"role": "system", "content": "Return STRICT JSON. Do not include commentary or code fences."},
        *messages,
    ]
    resp = await _openai().chat.completions.create(
        model=model,
        temperature=temperature,
        messages=messages2,
        max_tokens=max_tokens,
    )
    return _try_load_json(resp.choices[0].message.content or "")


# ---------- Typed records ----------

class EmployeeContext(BaseModel):
    employee_id: int
    full_name: str
    department: Optional[str] = None
    job_title: Optional[str] = None
    hire_date: Optional[date] = None
    manager_name: Optional[str] = None

class EmployeeWindow(BaseModel):
    avg_self_rating_90d: float = 0.0
    avg_mgr_rating_90d: float = 0.0
    avg_score_12m: float = 0.0
    present_90d: int = 0
    remote_90d: int = 0
    pto_90d: int = 0
    sick_90d: int = 0
    absent_90d: int = 0

class ObjectiveRow(BaseModel):
    objective_text: str
    due_date: Optional[date] = None
    status: Optional[str] = None

class ReviewRow(BaseModel):
    rating: float
    comments: Optional[str] = None
    when: Optional[date] = None


# ---------- DB helpers ----------

async def fetch_employee_context(db: AsyncSession, employee_id: int) -> Optional[EmployeeContext]:
    q = text("""
        SELECT employee_id, full_name, department, job_title, hire_date, manager_name
        FROM vw_ai_employee_context
        WHERE employee_id = :eid
        LIMIT 1
    """)
    row = (await db.execute(q, {"eid": employee_id})).mappings().first()
    return EmployeeContext(**row) if row else None

async def fetch_employee_window(db: AsyncSession, employee_id: int) -> EmployeeWindow:
    q = text("""
        SELECT
          COALESCE(avg_self_rating_90d,0) AS avg_self_rating_90d,
          COALESCE(avg_mgr_rating_90d,0)  AS avg_mgr_rating_90d,
          COALESCE(avg_score_12m,0)       AS avg_score_12m,
          COALESCE(present_90d,0)         AS present_90d,
          COALESCE(remote_90d,0)          AS remote_90d,
          COALESCE(pto_90d,0)             AS pto_90d,
          COALESCE(sick_90d,0)            AS sick_90d,
          COALESCE(absent_90d,0)          AS absent_90d
        FROM vw_ai_performance_window
        WHERE employee_id = :eid
        LIMIT 1
    """)
    row = (await db.execute(q, {"eid": employee_id})).mappings().first()
    return EmployeeWindow(**(row or {}))

async def fetch_recent_objectives(db: AsyncSession, employee_id: int, limit: int = 8) -> List[ObjectiveRow]:
    q = text("""
        SELECT objective_text, due_date, status
        FROM objective
        WHERE employee_id = :eid
        ORDER BY due_date DESC NULLS LAST
        LIMIT :lim
    """)
    rows = (await db.execute(q, {"eid": employee_id, "lim": limit})).mappings().all()
    return [ObjectiveRow(**r) for r in rows]

async def fetch_recent_self_assess(db: AsyncSession, employee_id: int, limit: int = 6) -> List[ReviewRow]:
    q = text("""
        SELECT sa.self_rating AS rating, sa.comments, sa.submission_date AS "when"
        FROM selfassessment sa
        JOIN objective o ON o.objective_id = sa.objective_id
        WHERE o.employee_id = :eid
        ORDER BY sa.submission_date DESC
        LIMIT :lim
    """)
    rows = (await db.execute(q, {"eid": employee_id, "lim": limit})).mappings().all()
    return [ReviewRow(**r) for r in rows]

async def fetch_recent_mgr_reviews(db: AsyncSession, employee_id: int, limit: int = 6) -> List[ReviewRow]:
    q = text("""
        SELECT mr.manager_rating AS rating, mr.comments, mr.review_date AS "when"
        FROM managerreview mr
        JOIN objective o ON o.objective_id = mr.objective_id
        WHERE o.employee_id = :eid
        ORDER BY mr.review_date DESC
        LIMIT :lim
    """)
    rows = (await db.execute(q, {"eid": employee_id, "lim": limit})).mappings().all()
    return [ReviewRow(**r) for r in rows]

async def fetch_department_window(db: AsyncSession, department: str) -> Dict[str, Any]:
    q = text("""
        SELECT
          COUNT(*)                                         AS headcount,
          AVG(avg_self_rating_90d)                         AS avg_self_rating_90d,
          AVG(avg_mgr_rating_90d)                          AS avg_mgr_rating_90d,
          AVG(avg_score_12m)                               AS avg_score_12m,
          SUM(present_90d)  AS present_90d,
          SUM(remote_90d)   AS remote_90d,
          SUM(pto_90d)      AS pto_90d,
          SUM(sick_90d)     AS sick_90d,
          SUM(absent_90d)   AS absent_90d
        FROM vw_ai_performance_window
        WHERE department = :d
    """)
    row = (await db.execute(q, {"d": department})).mappings().first() or {}
    return dict(row)


# ---------- Prompt builders ----------

def _fmt_obj_list(objs: List[ObjectiveRow]) -> str:
    if not objs:
        return "- none"
    out = []
    for o in objs:
        due = o.due_date.isoformat() if o.due_date else "-"
        status = o.status or "n/a"
        out.append(f"- {o.objective_text} (due {due}, status: {status})")
    return "\n".join(out)

def _fmt_reviews(kind: str, rows: List[ReviewRow]) -> str:
    if not rows:
        return f"- no recent {kind}"
    out = []
    for r in rows:
        d = r.when.isoformat() if r.when else "-"
        c = (r.comments or "").replace("\n", " ").strip()
        preview = (c[:140] + "...") if len(c) > 140 else c
        out.append(f"- {d}: {kind} rating {r.rating:.2f}{(' - ' + preview) if preview else ''}")
    return "\n".join(out)

def build_employee_prompt(
    ctx: EmployeeContext,
    win: EmployeeWindow,
    objectives: List[ObjectiveRow],
    self_rows: List[ReviewRow],
    mgr_rows: List[ReviewRow],
    tone: str = "balanced",
    window_text: Optional[str] = None,
    audience: str = "manager",
) -> str:
    attendance = (
        f"present {win.present_90d}, remote {win.remote_90d}, "
        f"PTO {win.pto_90d}, sick {win.sick_90d}, absent {win.absent_90d}"
    )
    period = window_text or "last 90 days (ratings) and last 12 months (overall score)"

    # Audience intent
    if (audience or "").lower() == "manager":
        guidance = (
            "Write for the employee's manager. Be concise and decision-oriented. "
            "Use bullets where helpful. Avoid 'you'—use the employee's first name. "
            "Ground claims in the metrics below; do not fabricate KPIs. "
            "Include: Snapshot (2–3 bullets), Strengths (3, with evidence), "
            "Gaps & Coaching (3, with action/owner/date), 90-Day Plan (3 bullets), "
            "Risk & Readiness (1–2 bullets), and Support Needed (1–2 bullets)."
        )
    else:
        guidance = (
            "Write fair, specific, bias-aware feedback for a general audience. "
            "2–3 sentence overview, 3 strengths, 2–3 areas to improve, and a positive close."
        )

    return (
        "You are an HR performance review assistant.\n\n"
        f"{guidance}\n\n"
        f"Employee: {ctx.full_name} (#{ctx.employee_id})\n"
        f"Role: {ctx.job_title or 'n/a'} | Department: {ctx.department or 'n/a'} | Manager: {ctx.manager_name or 'n/a'}\n"
        f"Tenure (hire): {ctx.hire_date or 'n/a'}\n"
        f"Period considered: {period}\n\n"
        "Metrics:\n"
        f"- Avg self rating 90d: {win.avg_self_rating_90d:.2f}\n"
        f"- Avg manager rating 90d: {win.avg_mgr_rating_90d:.2f}\n"
        f"- Avg performance score (12m): {win.avg_score_12m:.2f}\n"
        f"- Attendance mix (90d): {attendance}\n\n"
        "Recent objectives:\n"
        f"{_fmt_obj_list(objectives)}\n\n"
        "Recent self-assessments:\n"
        f"{_fmt_reviews('self', self_rows)}\n\n"
        "Recent manager reviews:\n"
        f"{_fmt_reviews('manager', mgr_rows)}\n\n"
        f"Tone: {tone}\n"
        "Return markdown."
    )

def build_department_prompt(
    department: str,
    win: Dict[str, Any],
    tone: str = "balanced",
    window_text: Optional[str] = None,
) -> str:
    period = window_text or "last 90 days (ratings/attendance) and last 12 months (overall score)"
    return (
        "You are an HR performance reviewer. Create a concise department narrative.\n\n"
        f"Department: {department}\n"
        f"Period: {period}\n\n"
        "Aggregates:\n"
        f"- Headcount in window: {win.get('headcount', 0)}\n"
        f"- Avg self rating 90d: {float(win.get('avg_self_rating_90d') or 0):.2f}\n"
        f"- Avg manager rating 90d: {float(win.get('avg_mgr_rating_90d') or 0):.2f}\n"
        f"- Avg score 12m: {float(win.get('avg_score_12m') or 0):.2f}\n"
        f"- Attendance totals (90d): present {win.get('present_90d',0)}, remote {win.get('remote_90d',0)}, PTO {win.get('pto_90d',0)}, sick {win.get('sick_90d',0)}, absent {win.get('absent_90d',0)}\n\n"
        f"Tone: {tone}\n\n"
        "Output sections:\n"
        "1) **Department Performance Summary** (3-5 sentences, grounded in aggregates).\n"
        "2) **Strengths** (3 bullets).\n"
        "3) **Risks** (3 bullets).\n"
        "4) **Recommendations** (3 numbered actions, specific but feasible).\n"
        "Avoid fabricating KPIs beyond the aggregates shown."
    )


# ---------- High-level service ----------

class AIService:
    def __init__(self, model: Optional[str] = None):
        self.model = model or getattr(settings, "OPENAI_MODEL", "") or ""

    # ---------- EMPLOYEE FEEDBACK (text) ----------
    async def employee_feedback(
        self,
        db: AsyncSession,
        *,
        employee_id: int,
        tone: str,
        period_label: Optional[str],
        audience: str = "manager",
    ) -> str:
        ctx = await fetch_employee_context(db, employee_id)
        if not ctx:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

        win = await fetch_employee_window(db, employee_id)
        objectives = await fetch_recent_objectives(db, employee_id)
        self_rows = await fetch_recent_self_assess(db, employee_id)
        mgr_rows = await fetch_recent_mgr_reviews(db, employee_id)

        prompt = build_employee_prompt(
            ctx, win, objectives, self_rows, mgr_rows,
            tone=tone, window_text=period_label, audience=audience
        )

        # Fallback if OpenAI not configured
        if not self.model or not getattr(settings, "OPENAI_API_KEY", None) or AsyncOpenAI is None:
            return (
                f"{ctx.full_name}: avg self {win.avg_self_rating_90d:.2f}, "
                f"avg manager {win.avg_mgr_rating_90d:.2f}, overall {win.avg_score_12m:.2f}. "
                "Strengths include steady delivery and ownership; focus areas include cross-team communication. "
                "Keep documenting progress and sharing weekly updates."
            )

        try:
            resp = await _openai().chat.completions.create(
                model=self.model,
                temperature=0.3,
                messages=[
                    {"role": "system", "content": "You are an expert HR performance reviewer."},
                    {"role": "user", "content": prompt},
                ],
                max_tokens=450,
            )
            return (resp.choices[0].message.content or "").strip()
        except Exception as e:
            log.warning("employee_feedback_openai_error", error=str(e))
            return (
                f"{ctx.full_name}: avg self {win.avg_self_rating_90d:.2f}, "
                f"avg manager {win.avg_mgr_rating_90d:.2f}, overall {win.avg_score_12m:.2f}. "
                "Strengths include steady delivery and ownership; focus areas include cross-team communication. "
                "Keep documenting progress and sharing weekly updates."
            )

    # ---------- EMPLOYEE FEEDBACK (JSON) ----------
    async def employee_feedback_json(
        self,
        db: AsyncSession,
        *,
        employee_id: int,
        tone: str,
        period_label: Optional[str],
        audience: str = "manager",
    ) -> Dict[str, Any]:
        ctx = await fetch_employee_context(db, employee_id)
        if not ctx:
            raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail="Employee not found")

        win = await fetch_employee_window(db, employee_id)
        objectives = await fetch_recent_objectives(db, employee_id)
        self_rows = await fetch_recent_self_assess(db, employee_id)
        mgr_rows = await fetch_recent_mgr_reviews(db, employee_id)

        prompt = build_employee_prompt(
            ctx, win, objectives, self_rows, mgr_rows,
            tone=tone, window_text=period_label, audience=audience
        )

        data = await _chat_json(
            [
                {
                    "role": "system",
                    "content": "Return JSON with keys: summary, strengths[], gaps[], recommendations[], tone."
                },
                {"role": "user", "content": prompt},
            ],
            model=self.model,
            temperature=0.2,
            max_tokens=700,
        )

        if not data:
            narrative = await self.employee_feedback(
                db, employee_id=employee_id, tone=tone, period_label=period_label, audience=audience
            )
            data = {
                "summary": narrative.split("\n")[0] if narrative else "",
                "strengths": ["Ownership"],
                "gaps": ["Cross-team communication"],
                "recommendations": ["Share weekly updates", "Partner with a cross-team mentor"],
                "tone": tone,
            }

        return {
            "employee_id": employee_id,
            "period": period_label,
            "tone": tone,
            **data,
        }

    # ---------- DEPARTMENT FEEDBACK (text) ----------
    async def department_feedback(
        self,
        db: AsyncSession,
        *,
        department: str,
        tone: str,
        period_label: Optional[str],
    ) -> str:
        win = await fetch_department_window(db, department)
        if not win:
            return f"{department}: no data."

        prompt = build_department_prompt(department, win, tone=tone, window_text=period_label)

        if not self.model or not getattr(settings, "OPENAI_API_KEY", None) or AsyncOpenAI is None:
            return (
                f"{department}: headcount {int(win.get('headcount') or 0)}, "
                f"avg self {float(win.get('avg_self_rating_90d') or 0):.2f}, "
                f"avg manager {float(win.get('avg_mgr_rating_90d') or 0):.2f}, "
                f"overall {float(win.get('avg_score_12m') or 0):.2f}. "
                "Strengths: delivery velocity; Risks: onboarding backlog; "
                "Recommendations: buddy program, weekly demos, cross-team pairing."
            )

        try:
            resp = await _openai().chat.completions.create(
                model=self.model,
                temperature=0.3,
                messages=[
                    {"role": "system", "content": "You are an expert HR performance reviewer."},
                    {"role": "user", "content": prompt},
                ],
                max_tokens=500,
            )
            return (resp.choices[0].message.content or "").strip()
        except Exception as e:
            log.warning("department_feedback_openai_error", error=str(e))
            return (
                f"{department}: headcount {int(win.get('headcount') or 0)}, "
                f"avg self {float(win.get('avg_self_rating_90d') or 0):.2f}, "
                f"avg manager {float(win.get('avg_mgr_rating_90d') or 0):.2f}, "
                f"overall {float(win.get('avg_score_12m') or 0):.2f}. "
                "Strengths: delivery velocity; Risks: onboarding backlog; "
                "Recommendations: buddy program, weekly demos, cross-team pairing."
            )

    # ---------- DEPARTMENT FEEDBACK (JSON) ----------
    async def department_feedback_json(
        self,
        db: AsyncSession,
        *,
        department: str,
        tone: str,
        period_label: Optional[str],
    ) -> Dict[str, Any]:
        win = await fetch_department_window(db, department)
        prompt = build_department_prompt(department, win or {}, tone=tone, window_text=period_label)

        data = await _chat_json(
            [
                {"role": "system", "content": "Return JSON with keys: summary, strengths[], risks[], actions[]."},
                {"role": "user", "content": prompt},
            ],
            model=self.model,
            temperature=0.2,
            max_tokens=700,
        )

        if not data:
            data = {
                "summary": f"{department} shows stable delivery; focus on onboarding and knowledge sharing.",
                "strengths": ["Ownership", "Delivery velocity", "Quality"],
                "risks": ["Onboarding backlog", "Cross-team silos", "Bus factor"],
                "actions": ["Buddy program", "Weekly demos", "Cross-team pairing"],
            }

        return {
            "department": department,
            "period": period_label,
            "tone": tone,
            **data,
        }

    # ---------- DEPARTMENT FEEDBACK FOR MANAGERS (text, manager voice) ----------
    async def department_feedback_manager(
        self,
        db: AsyncSession,
        *,
        department: str,
        tone: str = "balanced",
        period_label: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Manager-facing department narrative: Overall Summary, Strengths, Risks, Recommended Actions, Manager Focus.
        Returns dict with 'department', 'manager_summary', 'period'.
        """
        win = await fetch_department_window(db, department)
        win_json = json.dumps(win or {}, indent=2)

        # Fallback when no model configured
        if not self.model or not getattr(settings, "OPENAI_API_KEY", None) or AsyncOpenAI is None:
            summary = (
                f"### Department Review: {department}\n\n"
                f"**Overall Summary:** Headcount {int((win or {}).get('headcount') or 0)}. "
                f"Avg self {float((win or {}).get('avg_self_rating_90d') or 0):.2f}, "
                f"avg manager {float((win or {}).get('avg_mgr_rating_90d') or 0):.2f}, "
                f"12m score {float((win or {}).get('avg_score_12m') or 0):.2f}. "
                "Delivery is steady; focus on onboarding and cross-team pairing.\n\n"
                "**Strengths:** Delivery reliability; Ownership; Quality.\n"
                "**Risks:** Silos; Onboarding backlog; Bus factor.\n"
                "**Recommended Actions:** Buddy program; Weekly demos; Cross-team pairing.\n"
                "**Manager Focus:** Encourage PTO usage; Empower senior ICs as mentors; Standardize review templates."
            )
            return {"department": department, "manager_summary": summary, "period": period_label}

        prompt = (
            "You are an HR performance analyst creating a department summary **for managers**.\n"
            "Use the data below to produce an insightful, factual narrative.\n"
            "Include sections: Overall Summary, Strengths, Risks, Recommended Actions, and Manager Focus.\n"
            "Interpret trends and impacts; do not fabricate metrics not provided.\n\n"
            f"Department: {department}\nPeriod: {period_label or 'latest window'}\n"
            f"Data Summary (JSON):\n{win_json}\n\nTone: {tone}. Write in markdown."
        )
        try:
            resp = await _openai().chat.completions.create(
                model=self.model,
                temperature=0.5,
                messages=[
                    {"role": "system", "content": "You are an expert HR performance summarizer."},
                    {"role": "user", "content": prompt},
                ],
                max_tokens=800,
            )
            text_md = (resp.choices[0].message.content or "").strip()
            return {"department": department, "manager_summary": text_md, "period": period_label}
        except Exception as e:
            log.warning("department_feedback_manager_openai_error", error=str(e))
            summary = (
                f"### Department Review: {department}\n\n"
                f"**Overall Summary:** Headcount {int((win or {}).get('headcount') or 0)}. "
                f"Avg self {float((win or {}).get('avg_self_rating_90d') or 0):.2f}, "
                f"avg manager {float((win or {}).get('avg_mgr_rating_90d') or 0):.2f}, "
                f"12m score {float((win or {}).get('avg_score_12m') or 0):.2f}. "
                "Delivery is steady; focus on onboarding and cross-team pairing.\n\n"
                "**Strengths:** Delivery reliability; Ownership; Quality.\n"
                "**Risks:** Silos; Onboarding backlog; Bus factor.\n"
                "**Recommended Actions:** Buddy program; Weekly demos; Cross-team pairing.\n"
                "**Manager Focus:** Encourage PTO usage; Empower senior ICs as mentors; Standardize review templates."
            )
            return {"department": department, "manager_summary": summary, "period": period_label}

    # ---------- DRAFT REVIEW ----------
    async def draft_review(
        self,
        *,
        bullets: List[str],
        tone: str = "supportive",
        employee_name: Optional[str] = None,
    ) -> str:
        name = f" for {employee_name}" if employee_name else ""
        joined = "; ".join(bullets or [])
        if not self.model or not getattr(settings, "OPENAI_API_KEY", None) or AsyncOpenAI is None:
            return f"Draft review{name} ({tone}): {joined}"
        try:
            resp = await _openai().chat.completions.create(
                model=self.model,
                temperature=0.4,
                messages=[
                    {"role": "system", "content": "Rewrite the bullets into a cohesive performance paragraph."},
                    {"role": "user", "content": f"Tone: {tone}\nBullets:\n- " + "\n- ".join(bullets or [])},
                ],
                max_tokens=300,
            )
            return (resp.choices[0].message.content or "").strip()
        except Exception as e:
            log.warning("draft_review_openai_error", error=str(e))
            return f"Draft review{name} ({tone}): {joined}"

    # ---------- CHAT ----------
    async def general_chat(
        self,
        *,
        db: AsyncSession,
        user_id: str,
        message: str,
        date_from: Optional[str] = None,
        date_to: Optional[str] = None,
        department: Optional[str] = None,
        as_json: bool = False,  # JSON table/objects for UI
    ) -> Tuple[str | dict, List[dict], str]:
        q = (message or "").strip().lower()
        model = self.model

        # sanitize common placeholder departments (e.g., Swagger "string")
        if department and department.strip().lower() in {"string", "all", "any", "*", "%"}:
            department = None

        def _mk_table(title: str, rows: list[dict]) -> dict:
            cols = list(rows[0].keys()) if rows else []
            return {"type": "table", "title": title, "columns": cols, "rows": rows}

        # ---- List employees
        if "list all employees" in q or (q.startswith("list") and "employee" in q):
            params: Dict[str, Any] = {}
            sql = """
                SELECT e.employee_id,
                       e.first_name || ' ' || e.last_name AS full_name,
                       d.dept_name AS department,
                       j.job_title AS job_title,
                       e.hire_date
                  FROM employee e
             LEFT JOIN department d ON d.department_id = e.department_id
             LEFT JOIN job        j ON j.job_id        = e.job_id
            """
            if department:
                sql += " WHERE d.dept_name ILIKE :dept"
                params["dept"] = f"%{department}%"
            sql += " ORDER BY e.employee_id LIMIT 200"

            rows = (await db.execute(text(sql), params)).mappings().all()
            rows = [dict(r) for r in rows]
            sources = [{"type": "sql", "tables": ["employee", "department", "job"], "filters": {"department": department}}]
            if as_json:
                return _mk_table("Employees", rows), sources, model
            if not rows:
                return f"No employees found{f' in {department}' if department else ''}.", sources, model
            header = "| ID | Name | Department | Title | Hire Date |\n|---:|---|---|---|---|\n"
            lines = [
                f"| {r['employee_id']} | {r['full_name']} | {r.get('department') or ''} | {r.get('job_title') or ''} | {r.get('hire_date') or ''} |"
                for r in rows
            ]
            return "**Employees**\n\n" + header + "\n".join(lines), sources, model

        # ---- Salaries (latest)
        if any(k in q for k in ("salary", "salaries", "compensation")):
            params: Dict[str, Any] = {}
            sql = """
                SELECT e.employee_id,
                       e.first_name || ' ' || e.last_name AS full_name,
                       s.amount AS current_salary,
                       s.currency,
                       d.dept_name AS department,
                       j.job_title AS job_title
                  FROM salary s
                  JOIN employee e  ON e.employee_id = s.employee_id
             LEFT JOIN department d ON d.department_id = e.department_id
             LEFT JOIN job        j ON j.job_id        = e.job_id
                 WHERE s.effective_date = (
                       SELECT MAX(s2.effective_date) FROM salary s2
                       WHERE s2.employee_id = s.employee_id
                 )
            """
            if department:
                sql += " AND d.dept_name ILIKE :dept"
                params["dept"] = f"%{department}%"
            sql += " ORDER BY current_salary DESC NULLS LAST LIMIT 50"

            rows = (await db.execute(text(sql), params)).mappings().all()
            rows = [dict(r) for r in rows]
            sources = [{"type": "sql", "tables": ["salary", "employee", "department", "job"], "filters": {"department": department}}]
            if as_json:
                return _mk_table("Salaries (latest effective)", rows), sources, model
            if not rows:
                return "No salary records found.", sources, model
            header = "| ID | Name | Department | Title | Salary | Currency |\n|---:|---|---|---|---:|:---:|\n"
            lines = [
                f"| {r['employee_id']} | {r['full_name']} | {r.get('department') or ''} | {r.get('job_title') or ''} | {r.get('current_salary') or ''} | {r.get('currency') or ''} |"
                for r in rows
            ]
            return "**Salaries (latest effective)**\n\n" + header + "\n".join(lines), sources, model

        # ---- Performance scores (last 2 years)
        if any(k in q for k in ("performance", "scores", "score")):
            params: Dict[str, Any] = {}
            sql = """
                SELECT p.review_year,
                       p.employee_id,
                       e.first_name || ' ' || e.last_name AS full_name,
                       d.dept_name AS department,
                       j.job_title AS job_title,
                       p.score
                  FROM performancescore p
                  JOIN employee e ON e.employee_id = p.employee_id
             LEFT JOIN department d ON d.department_id = e.department_id
             LEFT JOIN job        j ON j.job_id        = e.job_id
                 WHERE p.review_year >= EXTRACT(YEAR FROM CURRENT_DATE)::int - 1
            """
            if department:
                sql += " AND d.dept_name ILIKE :dept"
                params["dept"] = f"%{department}%"
            sql += " ORDER BY p.review_year DESC, p.score DESC NULLS LAST LIMIT 200"

            rows = (await db.execute(text(sql), params)).mappings().all()
            rows = [dict(r) for r in rows]
            sources = [{"type": "sql", "tables": ["performancescore", "employee", "department", "job"], "filters": {"department": department}}]
            if as_json:
                return _mk_table("Performance Scores (last 2 years)", rows), sources, model
            if not rows:
                return "No performance scores found.", sources, model
            header = "| Year | ID | Name | Department | Title | Score |\n|:---:|---:|---|---|:---:|\n"
            lines = [
                f"| {r['review_year']} | {r['employee_id']} | {r['full_name']} | {r.get('department') or ''} | {r.get('job_title') or ''} | {r.get('score') or ''} |"
                for r in rows
            ]
            return "**Performance Scores (last 2 years)**\n\n" + header + "\n".join(lines), sources, model

        # ---- Fallback help
        help_md = (
            "I can help with:\n"
            "- **List all employees** (optionally by department)\n"
            "- **Salaries** (latest effective)\n"
            "- **Performance scores** (last 2 years)\n\n"
            "Try: `List all employees in Engineering` or `show salaries`."
        )
        if as_json:
            return {"type": "help", "message": help_md}, [], model
        return help_md, [], model
