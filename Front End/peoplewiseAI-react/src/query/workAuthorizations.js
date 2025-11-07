import { api } from "./client.js";

export async function listWorkAuths(params={}){ return api.get("/api/v1/work-authorizations/", { params }).then(r=>r.data); }
export async function getWorkAuth(id){ return api.get(`/api/v1/work-authorizations/${id}`).then(r=>r.data); }
export async function createWorkAuth(payload){ return api.post("/api/v1/work-authorizations/", payload).then(r=>r.data); }
export async function updateWorkAuth(id, payload){ return api.patch(`/api/v1/work-authorizations/${id}`, payload).then(r=>r.data); }
export async function deleteWorkAuth(id){ return api.delete(`/api/v1/work-authorizations/${id}`).then(r=>r.data); }
