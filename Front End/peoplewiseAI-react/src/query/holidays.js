import { api } from "./client.js";

export async function listHolidays(params={}){ return api.get("/api/v1/holidays/", { params }).then(r=>r.data); }
export async function createHoliday(payload){ return api.post("/api/v1/holidays/", payload).then(r=>r.data); }
export async function updateHoliday(id, payload){ return api.patch(`/api/v1/holidays/${id}`, payload).then(r=>r.data); }
export async function deleteHoliday(id){ return api.delete(`/api/v1/holidays/${id}`).then(r=>r.data); }
