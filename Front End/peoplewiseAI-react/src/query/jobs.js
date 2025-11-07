// src/query/jobs.js
import api from "./client.js"; // default import

export async function listJobs(params = {}) {
    const res = await api.get("/api/v1/jobs/", { params });
    return res.data;
}

export async function getJob(job_id) {
    const res = await api.get(`/api/v1/jobs/${job_id}`);
    return res.data;
}

export async function createJob(payload) {
    const res = await api.post("/api/v1/jobs/", payload);
    return res.data;
}

export async function updateJob(job_id, payload) {
    const res = await api.patch(`/api/v1/jobs/${job_id}`, payload);
    return res.data;
}

export async function deleteJob(job_id) {
    const res = await api.delete(`/api/v1/jobs/${job_id}`);
    return res.data;
}
export { listCandidates } from "./candidates.js";
