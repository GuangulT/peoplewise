// src/query/applications.js
import api from "./client.js";

/**
 * Upload resume (multipart/form-data).
 * @param {number} application_id
 * @param {File|Blob} file
 */

export async function listApplications(params = {}) {
    const { page = 1, limit = 20, opening_id } = params;
    const res = await api.get("/api/v1/applications/", { params: { page, limit, opening_id } });
    return res.data;
}
export async function getApplication(id) {
    const res = await api.get(`/api/v1/applications/${id}`);
    return res.data;
}
export async function createApplication(payload) {
    const res = await api.post("/api/v1/applications/", payload);
    return res.data;
}
export async function updateApplication(id, payload) {
    const res = await api.patch(`/api/v1/applications/${id}`, payload);
    return res.data;
}
export async function deleteApplication(id) {
    const res = await api.delete(`/api/v1/applications/${id}`);
    return res.data;
}
export async function listStages(application_id) {
    const res = await api.get(`/api/v1/applications/${application_id}/stages`);
    return res.data;
}
export async function addStage(application_id, payload) {
    const res = await api.post(`/api/v1/applications/${application_id}/stages`, payload);
    return res.data;
}
export async function listResumes(application_id) {
    const res = await api.get(`/api/v1/applications/${application_id}/resumes`);
    return res.data;
}
export async function addResume(application_id, payload) {
    const res = await api.post(`/api/v1/applications/${application_id}/resumes`, payload);
    return res.data;
}
