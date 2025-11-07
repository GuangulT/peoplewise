// src/query/candidates.js
// Candidate ranking and candidate lists

import api from "./client.js";

/* =========================
   Candidate Ranking (candidateranking)
   ========================= */

/**
 * List candidate rankings, e.g. by job_id.
 * @param {Object} params
 * @param {number} [params.page=1]
 * @param {number} [params.limit=20]
 * @param {number} [params.job_id]
 */
export async function listCandidateRankings(params = {}) {
    const { page = 1, limit = 20, job_id } = params;
    const res = await api.get("/api/v1/candidates/rankings", {
        params: { page, limit, job_id },
    });
    return res.data;
}

/** Get a single candidate ranking by id */
export async function getCandidateRanking(candidate_ranking_id) {
    const res = await api.get(
        `/api/v1/candidates/rankings/${candidate_ranking_id}`
    );
    return res.data;
}

/** Create a candidate ranking */
export async function createCandidateRanking(payload) {
    // { job_id, candidate_name, candidate_email?, ranking_score, ranked_date? }
    const res = await api.post("/api/v1/candidates/rankings", payload);
    return res.data;
}

/** Update a candidate ranking */
export async function updateCandidateRanking(candidate_ranking_id, payload) {
    const res = await api.patch(
        `/api/v1/candidates/rankings/${candidate_ranking_id}`,
        payload
    );
    return res.data;
}

/** Delete a candidate ranking */
export async function deleteCandidateRanking(candidate_ranking_id) {
    const res = await api.delete(
        `/api/v1/candidates/rankings/${candidate_ranking_id}`
    );
    return res.data;
}

/* =========================
   Candidate Convenience (from Applications)
   ========================= */

/**
 * List candidates for an opening using Applications list,
 * then map into {application_id, candidate_name, candidate_email, applied_at, source}
 */
export async function listCandidatesByOpening(opening_id, { page = 1, limit = 20 } = {}) {
    const res = await api.get("/api/v1/applications/", {
        params: { opening_id, page, limit },
    });
    // normalize shape if backend returns {success,data:{items:[]}}
    const payload = res.data?.data?.items || res.data?.items || res.data || [];
    return payload.map((a) => ({
        application_id: a.application_id ?? a.id,
        candidate_name: a.candidate_name,
        candidate_email: a.candidate_email,
        applied_at: a.applied_at,
        source: a.source,
    }));
}

/**
 * Generic candidate list for the UI. If opening_id is provided it returns
 * candidates for that opening; otherwise it returns a general list of
 * applications mapped into a candidate-friendly shape.
 *
 * Returns an array of objects with fields: { candidate_id, name, email, ai_score }
 */
export async function listCandidates({ opening_id, page = 1, limit = 50 } = {}) {
    if (opening_id) {
        const apps = await listCandidatesByOpening(opening_id, { page, limit });
        return apps.map((a) => ({
            candidate_id: a.application_id,
            name: a.candidate_name,
            email: a.candidate_email,
            ai_score: a.ai_score ?? null,
        }));
    }

    // No opening_id: fetch applications and map into candidate objects
    const res = await api.get("/api/v1/applications/", { params: { page, limit } });
    const payload = res.data?.data?.items || res.data?.items || res.data || [];
    return payload.map((a) => ({
        candidate_id: a.candidate_id ?? a.application_id ?? a.id,
        name:
            a.candidate_name ||
            (a.candidate ? `${a.candidate.first_name || ""} ${a.candidate.last_name || ""}`.trim() : `${a.first_name || ""} ${a.last_name || ""}`.trim()),
    email: a.candidate_email ?? a.email ?? (a.candidate && a.candidate.email) ?? null,
        ai_score: a.ai_score ?? a.score ?? null,
    }));
}
