# src/api/v1/endpoints/ai.py
from fastapi import (
    APIRouter,
    Depends,
    status,
    HTTPException,
    Request,
    Header,
    File,
    UploadFile,
)
from sqlalchemy.ext.asyncio import AsyncSession
from typing import Optional
import structlog

from src.db.database import get_db
from src.db.ai_readonly import get_ai_db
from src.core.config import settings

# Schemas
from src.schemas.ai import (
    EmployeeFeedbackRequest,
    DepartmentFeedbackRequest,
    DraftReviewRequest,
    SuccessResponse,
    ChatRequest,
)
from src.schemas.ai_resume import ScreenJobIn  # resume-specific schema types

from src.services.ai_service import AIService
from src.services.ai_resume_service import AIResumeService

# Optional: if you also want Bearer auth as fallback
from src.auth.fastapi_users_setup import current_active_user

log = structlog.get_logger(__name__)
router = APIRouter()


def get_ai_service() -> AIService:
    return AIService()


def get_resume_service() -> AIResumeService:
    return AIResumeService()


async def get_ai_auth(
    request: Request,
    x_api_key: Optional[str] = Header(None, alias="x-api-key"),
):
    """
    Accept either:
    - x-api-key == settings.AI_SERVICE_API_KEY
    - Bearer JWT via fastapi-users (current_active_user)
    """
    # Service key path
    if x_api_key and settings.AI_SERVICE_API_KEY and x_api_key == settings.AI_SERVICE_API_KEY:
        log.info("ai_auth_ok", via="x-api-key")
        return {"id": settings.AI_SERVICE_USER_ID, "role": "service"}

    # Bearer path
    try:
        user = await current_active_user(request)
        log.info("ai_auth_ok", via="bearer", user_id=str(getattr(user, "id", "")))
        return user
    except Exception:
        log.warning("ai_auth_failed")
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Unauthorized")


@router.get("/ping", summary="Health ping")
async def ai_ping():
    return {"ok": True, "service": "PeopleWise AI"}


@router.post("/feedback/employee", response_model=SuccessResponse)
async def ai_feedback_employee(
    req: EmployeeFeedbackRequest,
    db: AsyncSession = Depends(get_db),
    svc: AIService = Depends(get_ai_service),
):
    period = None
    if req.from_ or req.to:
        period = f"{req.from_ or '?'} → {req.to or '?'}"

    if req.format == "json":
        data = await svc.employee_feedback_json(
            db, employee_id=req.employee_id, tone=req.tone or "balanced", period_label=period
        )
        return SuccessResponse(success=True, data=data)

    text = await svc.employee_feedback(
        db, employee_id=req.employee_id, tone=req.tone or "balanced", period_label=period
    )
    # include both a specific key and a generic `answer` for frontend compatibility
    return SuccessResponse(success=True, data={"feedback": text})


@router.post("/feedback/department", response_model=SuccessResponse)
async def ai_feedback_department(
    req: DepartmentFeedbackRequest,
    db: AsyncSession = Depends(get_db),
    svc: AIService = Depends(get_ai_service),
):
    period = None
    if req.from_ or req.to:
        period = f"{req.from_ or '?'} → {req.to or '?'}"

    if req.format == "json":
        data = await svc.department_feedback_json(
            db, department=req.department, tone=req.tone or "balanced", period_label=period
        )
        return SuccessResponse(success=True, data=data)

    text = await svc.department_feedback(
        db, department=req.department, tone=req.tone or "balanced", period_label=period
    )
    # Return a single `feedback` key for frontend simplicity
    return SuccessResponse(success=True, data={"feedback": text})



@router.post(
    "/draft-review",
    response_model=SuccessResponse,
    status_code=status.HTTP_200_OK,
    summary="Rewrite bullet points into a review paragraph (ChatGPT)",
)
async def ai_draft_review(
    req: DraftReviewRequest,
    db: AsyncSession = Depends(get_db),
):
    # Optional: fetch employee name for nicer prompt
    employee_name = None
    if req.employee_id:
        from sqlalchemy import text

        row = (
            await db.execute(
                text("SELECT first_name, last_name FROM employee WHERE employee_id=:eid"),
                {"eid": req.employee_id},
            )
        ).first()
        if row:
            employee_name = f"{row[0]} {row[1]}".strip()

    service = AIService()
    paragraph = await service.draft_review(
        bullets=req.bullets,
        tone=req.tone or "supportive",
        employee_name=employee_name,
    )
    # Return a single `feedback` key for consistency with other endpoints
    return SuccessResponse(success=True, message=None, data={"feedback": paragraph})


@router.post("/chat", response_model=SuccessResponse, name="ai_chat")
async def ai_chat(
    req: ChatRequest,
    db: AsyncSession = Depends(get_ai_db),
    auth=Depends(get_ai_auth),
    ai: AIService = Depends(get_ai_service),
    request: Request = None,
):
    cid = getattr(getattr(request, "state", None), "correlation_id", None)
    try:
        department = (req.department or "").strip() or None
        dt_from = (req.from_ or "").strip() or None
        dt_to = (req.to or "").strip() or None
        user_id = str(getattr(auth, "id", None) or (auth.get("id") if isinstance(auth, dict) else "")) or "unknown"

        answer, sources, model = await ai.general_chat(
            db=db,
            user_id=user_id,
            message=req.message,
            date_from=dt_from,
            date_to=dt_to,
            department=department,
            as_json=(req.format == "json"),  # support JSON answers
        )

        return SuccessResponse(
            success=True,
            data={"answer": answer, "sources": sources, "model": model, "format": req.format},
        )
    except HTTPException:
        raise
    except Exception as e:
        log.exception("ai_chat_error", correlation_id=cid, error=str(e))
        raise HTTPException(status_code=500, detail="AI chat failed")


# ---------------- AI RESUME ENDPOINTS ----------------

@router.post("/resume/upload/{opening_id}", response_model=SuccessResponse)
async def ai_resume_upload(
    opening_id: int,
    request: Request,
    db: AsyncSession = Depends(get_db),
    svc: AIResumeService = Depends(get_resume_service),
):
    form = await request.form()
    file = form.get("file")
    if not file:
        raise HTTPException(status_code=400, detail="Missing file")
    res = await svc.upload_and_parse(db, opening_id, file)
    return SuccessResponse(success=True, data=res)


@router.post("/resume/screen-opening/{opening_id}", response_model=SuccessResponse)
async def ai_resume_screen_opening(
    opening_id: int,
    payload: ScreenJobIn,
    db: AsyncSession = Depends(get_db),
    svc: AIResumeService = Depends(get_resume_service),
):
    data = await svc.screen_opening(db, opening_id, criteria=payload.filters)
    return SuccessResponse(success=True, data={"ranked": data})


@router.get("/resume/match-report/{application_id}", response_model=SuccessResponse)
async def ai_resume_match_report(
    application_id: int,
    db: AsyncSession = Depends(get_db),
    svc: AIResumeService = Depends(get_resume_service),
):
    data = await svc.match_report(db, application_id)
    return SuccessResponse(success=True, data=data)
