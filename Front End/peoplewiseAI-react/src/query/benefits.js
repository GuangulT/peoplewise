import { authFetch } from "./auth.js";
const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

export async function listPlans(params = {}) {
    const u = new URL(`${API}/api/v1/benefits/plans`);
    Object.entries(params).forEach(([k, v]) => {
        if (v != null && v !== "") u.searchParams.set(k, v);
    });
    const res = await authFetch(u.toString());
    const text = await res.text();
    let json = null;
    try { json = JSON.parse(text); } catch { throw new Error("Invalid JSON from /benefits/plans"); }
    if (!res.ok) throw new Error(json?.detail || json?.message || `HTTP ${res.status}`);
    return json; // { total, items: [...] } per your Swagger
}

export async function listEnrollments(employeeId) {
    if (!employeeId) return [];
    const u = `${API}/api/v1/benefits/enrollments/${employeeId}`;
    const res = await authFetch(u);
    const text = await res.text();
    let json = null;
    try { json = JSON.parse(text); } catch { throw new Error("Invalid JSON from /benefits/enrollments"); }
    if (!res.ok) throw new Error(json?.detail || json?.message || `HTTP ${res.status}`);
    return json; // should be an array of enrollment objects
}
