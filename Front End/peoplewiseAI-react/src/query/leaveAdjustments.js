import { api } from "./client.js";

export async function listAdjustments(params={}){ return api.get("/api/v1/leave-adjustments/", { params }).then(r=>r.data); }
export async function createAdjustment(payload){ return api.post("/api/v1/leave-adjustments/", payload).then(r=>r.data); }
