from __future__ import annotations
from datetime import datetime, timezone
from typing import Optional, List, Tuple
from sqlalchemy import select, update, delete, func, and_
from sqlalchemy.ext.asyncio import AsyncSession

from src.models.recruitment import (
    Application, ApplicationResume, ApplicationStage, CandidateRanking
)

# Simple pagination helper
def _paginate(stmt, page: int, limit: int):
    page = max(1, page or 1)
    limit = max(1, min(limit or 20, 100))
    return stmt.offset((page - 1) * limit).limit(limit), page, limit

class RecruitingService:

    # ----- Applications -----
    async def list_applications(
        self, db: AsyncSession, *, opening_id: Optional[int] = None,
        search: Optional[str] = None, page: int = 1, limit: int = 20
    ):
        stmt = select(Application).order_by(Application.applied_at.desc())
        if opening_id:
            stmt = stmt.where(Application.opening_id == opening_id)
        if search:
            like = f"%{search.lower()}%"
            stmt = stmt.where(
                func.lower(Application.candidate_name).like(like) |
                func.lower(Application.candidate_email).like(like) |
                func.lower(Application.source).like(like)
            )
        count_stmt = select(func.count()).select_from(stmt.subquery())
        stmt, page, limit = _paginate(stmt, page, limit)

        total = (await db.execute(count_stmt)).scalar_one()
        items = (await db.execute(stmt)).scalars().all()
        return {"items": items, "pagination": {
            "page": page, "limit": limit, "total_items": total,
            "total_pages": (total + limit - 1) // limit,
            "has_next": page * limit < total, "has_prev": page > 1
        }}

    async def get_application(self, db: AsyncSession, application_id: int):
        return await db.get(Application, application_id)

    async def create_application(self, db: AsyncSession, payload):
        applied_at = payload.applied_at or datetime.now(timezone.utc)
        obj = Application(
            opening_id=payload.opening_id,
            candidate_name=payload.candidate_name,
            candidate_email=payload.candidate_email,
            source=payload.source,
            applied_at=applied_at,
        )
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return obj

    async def update_application(self, db: AsyncSession, application_id: int, payload):
        obj = await db.get(Application, application_id)
        if not obj:
            return None
        for f in ("candidate_name", "candidate_email", "source"):
            v = getattr(payload, f, None)
            if v is not None:
                setattr(obj, f, v)
        await db.commit()
        await db.refresh(obj)
        return obj

    async def delete_application(self, db: AsyncSession, application_id: int):
        obj = await db.get(Application, application_id)
        if not obj:
            return False
        await db.delete(obj)
        await db.commit()
        return True

    # ----- Application Stages -----
    async def list_stages(self, db: AsyncSession, application_id: int):
        stmt = select(ApplicationStage).where(ApplicationStage.application_id == application_id).order_by(ApplicationStage.entered_at.desc())
        return (await db.execute(stmt)).scalars().all()

    async def add_stage(self, db: AsyncSession, application_id: int, payload):
        obj = ApplicationStage(
            application_id=application_id,
            stage_name=payload.stage_name,
            entered_at=payload.entered_at or datetime.now(timezone.utc),
            exited_at=payload.exited_at,
            decision=payload.decision,
        )
        db.add(obj)
        await db.commit()
        return obj

    async def update_stage(self, db: AsyncSession, application_id: int, stage_name: str, entered_at: datetime, payload):
        stmt = select(ApplicationStage).where(
            and_(
                ApplicationStage.application_id == application_id,
                ApplicationStage.stage_name == stage_name,
                ApplicationStage.entered_at == entered_at,
            )
        )
        obj = (await db.execute(stmt)).scalars().first()
        if not obj:
            return None
        if payload.exited_at is not None:
            obj.exited_at = payload.exited_at
        if payload.decision is not None:
            obj.decision = payload.decision
        await db.commit()
        return obj

    async def delete_stage(self, db: AsyncSession, application_id: int, stage_name: str, entered_at: datetime):
        stmt = select(ApplicationStage).where(
            and_(
                ApplicationStage.application_id == application_id,
                ApplicationStage.stage_name == stage_name,
                ApplicationStage.entered_at == entered_at,
            )
        )
        obj = (await db.execute(stmt)).scalars().first()
        if not obj:
            return False
        await db.delete(obj)
        await db.commit()
        return True

    # ----- Application Resumes (metadata only) -----
    async def list_resumes(self, db: AsyncSession, application_id: int):
        stmt = select(ApplicationResume).where(ApplicationResume.application_id == application_id).order_by(ApplicationResume.uploaded_at.desc())
        return (await db.execute(stmt)).scalars().all()

    async def add_resume(self, db: AsyncSession, application_id: int, payload):
        obj = ApplicationResume(
            application_id=application_id,
            file_name=payload.file_name,
            content_text=payload.content_text,
            uploaded_at=payload.uploaded_at or datetime.now(timezone.utc),
        )
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return obj

    async def delete_resume(self, db: AsyncSession, application_id: int, resume_id: int):
        stmt = select(ApplicationResume).where(
            ApplicationResume.id == resume_id,
            ApplicationResume.application_id == application_id
        )
        obj = (await db.execute(stmt)).scalars().first()
        if not obj:
            return False
        await db.delete(obj)
        await db.commit()
        return True

    # ----- Candidate Rankings -----
    async def list_rankings(self, db: AsyncSession, *, job_id: Optional[int] = None, page: int = 1, limit: int = 20):
        stmt = select(CandidateRanking).order_by(CandidateRanking.ranked_date.desc(), CandidateRanking.ranking_score.desc())
        if job_id:
            stmt = stmt.where(CandidateRanking.job_id == job_id)
        count_stmt = select(func.count()).select_from(stmt.subquery())
        stmt, page, limit = _paginate(stmt, page, limit)
        total = (await db.execute(count_stmt)).scalar_one()
        items = (await db.execute(stmt)).scalars().all()
        return {"items": items, "pagination": {
            "page": page, "limit": limit, "total_items": total,
            "total_pages": (total + limit - 1) // limit,
            "has_next": page * limit < total, "has_prev": page > 1
        }}

    async def get_ranking(self, db: AsyncSession, candidate_ranking_id: int):
        return await db.get(CandidateRanking, candidate_ranking_id)

    async def create_ranking(self, db: AsyncSession, payload):
        obj = CandidateRanking(
            job_id=payload.job_id,
            candidate_name=payload.candidate_name,
            candidate_email=payload.candidate_email,
            ranking_score=payload.ranking_score,
            ranked_date=payload.ranked_date or datetime.now().date(),
        )
        db.add(obj)
        await db.commit()
        await db.refresh(obj)
        return obj

    async def update_ranking(self, db: AsyncSession, candidate_ranking_id: int, payload):
        obj = await db.get(CandidateRanking, candidate_ranking_id)
        if not obj:
            return None
        for f in ("candidate_email", "ranking_score", "ranked_date"):
            v = getattr(payload, f, None)
            if v is not None:
                setattr(obj, f, v)
        await db.commit()
        await db.refresh(obj)
        return obj

    async def delete_ranking(self, db: AsyncSession, candidate_ranking_id: int):
        obj = await db.get(CandidateRanking, candidate_ranking_id)
        if not obj:
            return False
        await db.delete(obj)
        await db.commit()
        return True

# DI helper
def get_recruiting_service():
    return RecruitingService()
