# src/services/ai_resume_service.py
from __future__ import annotations

import json
import logging
from typing import Any, Dict, List, Tuple

from sqlalchemy import text
from sqlalchemy.ext.asyncio import AsyncSession

from src.services.ai_config import get_ai_config

log = logging.getLogger(__name__)

def _safe_decode(data: bytes) -> str:
    for enc in ("utf-8", "utf-8-sig", "cp1252"):
        try:
            return data.decode(enc)
        except UnicodeDecodeError:
            continue
    return data.decode("utf-8", errors="ignore")

class AIResumeService:
    def __init__(self) -> None:
        # This will now be robust to non-UTF8 JSON thanks to ai_config.py
        self.cfg = get_ai_config().resume

    # ---------- Upload & parse ----------
    async def upload_and_parse(self, db: AsyncSession, opening_id: int, file) -> Dict[str, Any]:
        """
        Very simple parser: read text from uploaded file (txt/pdf/docx parsing can be added later).
        'file' may be Starlette UploadFile or raw bytes-like; handle both.
        """
        filename = getattr(file, "filename", "resume.txt")
        if hasattr(file, "read"):
            content = await file.read()  # UploadFile
        else:
            content = file  # assume bytes
        text_content = _safe_decode(content)
        # trivial parse: just a stub — return first 1k chars
        preview = text_content[:1000]
        return {"opening_id": opening_id, "filename": filename, "preview": preview}

    # ---------- Screening ----------
    async def screen_opening(self, db: AsyncSession, opening_id: int, criteria: Dict[str, Any] | None = None) -> List[Dict[str, Any]]:
        """
        Fetch candidates for the opening, compute a simple match score from known keywords,
        and UPSERT into ai_candidate_score.
        """
        criteria = criteria or {}
        # fetch applications for this opening
        rows = (
            await db.execute(
                text(
                    """
                    SELECT a.application_id, a.opening_id, jo.job_id,
                           COALESCE(a.resume_text, '') AS resume_text,
                           COALESCE(a.cover_letter_text, '') AS cover_text
                    FROM application a
                    JOIN job_opening jo ON jo.opening_id = a.opening_id
                    WHERE a.opening_id = :oid
                    ORDER BY a.application_id ASC
                    """
                ),
                {"oid": opening_id},
            )
        ).mappings().all()

        results: List[Dict[str, Any]] = []
        for r in rows:
            score, strengths, gaps, keywords = self._score_candidate(r["resume_text"], r["cover_text"])
            # upsert
            await db.execute(
                text(
                    """
                    INSERT INTO ai_candidate_score (opening_id, application_id, job_id, match_score, strengths, gaps, keywords, created_at)
                    VALUES (:opening_id, :application_id, :job_id, :score, :strengths, :gaps, :keywords::jsonb, NOW())
                    ON CONFLICT (application_id) DO UPDATE
                      SET match_score = EXCLUDED.match_score,
                          strengths   = EXCLUDED.strengths,
                          gaps        = EXCLUDED.gaps,
                          keywords    = EXCLUDED.keywords,
                          created_at  = EXCLUDED.created_at
                    """
                ),
                {
                    "opening_id": r["opening_id"],
                    "application_id": r["application_id"],
                    "job_id": r["job_id"],
                    "score": round(score, 2),
                    "strengths": strengths,
                    "gaps": gaps,
                    "keywords": json.dumps(keywords),
                },
            )
            results.append(
                {
                    "application_id": r["application_id"],
                    "opening_id": r["opening_id"],
                    "job_id": r["job_id"],
                    "score": round(score, 2),
                    "strengths": strengths,
                    "gaps": gaps,
                    "keywords": keywords,
                }
            )

        await db.commit()
        return results

    async def match_report(self, db: AsyncSession, application_id: int) -> Dict[str, Any]:
        row = (
            await db.execute(
                text(
                    """
                    SELECT s.application_id, s.opening_id, s.job_id, s.match_score, s.strengths, s.gaps, s.keywords, s.created_at,
                           jo.status
                    FROM ai_candidate_score s
                    JOIN job_opening jo ON jo.opening_id = s.opening_id
                    WHERE s.application_id = :aid
                    """
                ),
                {"aid": application_id},
            )
        ).mappings().first()
        if not row:
            return {"application_id": application_id, "error": "No score found"}
        return dict(row)

    # ---------- trivial scoring (placeholder) ----------
    def _score_candidate(self, resume_text: str, cover_text: str) -> Tuple[float, str, str, List[str]]:
        text_all = f"{resume_text}\n{cover_text}".lower()
        taxonomy = self.cfg.skills_taxonomy or {}
        synonyms = self.cfg.synonyms or {}

        # Expand synonyms
        expanded_keys = set(taxonomy.keys())
        for k, syns in synonyms.items():
            if isinstance(syns, list):
                for s in syns:
                    expanded_keys.add(s)

        hits = []
        for key in expanded_keys:
            if key and key.lower() in text_all:
                hits.append(key)

        # naive score: 100 * (#hits / (len(expanded_keys)+3))
        denom = max(len(expanded_keys) + 3, 1)
        score = 100.0 * (len(hits) / denom)

        strengths = "Keywords matched: " + ", ".join(hits[:10]) if hits else "No obvious keyword matches"
        gaps = "Consider adding explicit skills keywords"
        return score, strengths, gaps, hits[:50]
