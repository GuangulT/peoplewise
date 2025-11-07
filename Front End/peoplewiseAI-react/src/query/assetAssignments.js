import { api } from "./client.js";

export async function createAssignment(payload){ return api.post("/api/v1/assets/assignments", payload).then(r=>r.data); }
export async function returnAssignment(assignmentId){ return api.post(`/api/v1/assets/assignments/${assignmentId}/return`).then(r=>r.data); }
