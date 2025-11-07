// src/query/assets.js
import api from "./client.js";   // <-- was { api } from "./client.js"

export async function listAssets(params = {}) {
    return api.get("/api/v1/assets/", { params }).then(r => r.data);
}
export async function getAsset(id) {
    return api.get(`/api/v1/assets/${id}`).then(r => r.data);
}
export async function createAsset(payload) {
    return api.post("/api/v1/assets/", payload).then(r => r.data);
}
export async function updateAsset(id, payload) {
    return api.patch(`/api/v1/assets/${id}`, payload).then(r => r.data);
}
export async function deleteAsset(id) {
    return api.delete(`/api/v1/assets/${id}`).then(r => r.data);
}
export async function assignAsset(payload) {
    return api.post("/api/v1/assets/assignments", payload).then(r => r.data);
}
export async function returnAssignment(id) {
    return api.post(`/api/v1/assets/assignments/${id}/return`).then(r => r.data);
}
