import { api } from "./client.js";

export async function listCerts(params={}){ return api.get("/api/v1/certifications/", { params }).then(r=>r.data); }
export async function getCert(id){ return api.get(`/api/v1/certifications/${id}`).then(r=>r.data); }
export async function createCert(payload){ return api.post("/api/v1/certifications/", payload).then(r=>r.data); }
export async function updateCert(id, payload){ return api.patch(`/api/v1/certifications/${id}`, payload).then(r=>r.data); }
export async function deleteCert(id){ return api.delete(`/api/v1/certifications/${id}`).then(r=>r.data); }
