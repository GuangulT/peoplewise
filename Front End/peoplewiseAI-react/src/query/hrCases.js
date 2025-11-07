// src/query/hrCases.js
import api from "./client.js";

/**
 * List all HR cases (support tickets, employee issues, etc.)
 * @param {Object} params
 * @param {number} [params.page=1]
 * @param {number} [params.limit=20]
 * @param {string} [params.status]
 * @param {number} [params.employee_id]
 */
export async function listHRCases(params = {}) {
    const { page = 1, limit = 20, status, employee_id } = params;
    const res = await api.get("/api/v1/hr-cases/", {
        params: { page, limit, status, employee_id },
    });
    return res.data;
}

/** Get single HR case by ID */
export async function getHRCase(case_id) {
    const res = await api.get(`/api/v1/hr-cases/${case_id}`);
    return res.data;
}

/** Create a new HR case */
export async function createHRCase(payload) {
    // e.g. { employee_id, subject, description, category, priority }
    const res = await api.post("/api/v1/hr-cases/", payload);
    return res.data;
}

/** Update existing HR case */
export async function updateHRCase(case_id, payload) {
    const res = await api.patch(`/api/v1/hr-cases/${case_id}`, payload);
    return res.data;
}

/** Delete HR case */
export async function deleteHRCase(case_id) {
    const res = await api.delete(`/api/v1/hr-cases/${case_id}`);
    return res.data;
}
