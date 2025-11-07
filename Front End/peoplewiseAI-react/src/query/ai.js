// src/query/ai.js
const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
import api from "./client.js";

function headers() {
    const t = localStorage.getItem("access_token");
    return {
        "Content-Type": "application/json",
        Accept: "application/json",
        ...(t ? { Authorization: `Bearer ${t}` } : {}),
    };
}

/** shared fetch that unwraps { success, data } and tolerates raw strings */
async function fetchJson(path, body) {
    const res = await fetch(`${API}${path}`, {
        method: "POST",
        headers: headers(),
        credentials: "include",
        body: JSON.stringify(body || {}),
    });

    let json = null;
    try {
        json = await res.json();
    } catch {
        // ignore
    }

    if (!res.ok) {
        const msg =
            json?.detail || json?.message || json?.error?.message || `${res.status} ${res.statusText}`;
        throw new Error(msg);
    }

    // unwrap SuccessResponse
    if (json && typeof json === "object" && "success" in json) {
        return json.data ?? json.message ?? json;
    }
    return json;
}

export async function ping() {
    const res = await fetch(`${API}/api/v1/ai/ping`, {
        method: "GET",
        headers: headers(),
        credentials: "include",
    });
    let json = null;
    try {
        json = await res.json();
    } catch { }
    if (!res.ok) throw new Error(json?.detail || "AI service unavailable");
    return json?.data ?? json ?? "ok";
}

/** POST /api/v1/ai/chat  — { message, from?, to?, department? } */
export async function aiChat({ message, from, to, department } = {}) {
    return fetchJson("/api/v1/ai/chat", {
        message,
        ...(from ? { from } : {}),
        ...(to ? { to } : {}),
        ...(department ? { department } : {}),
    });
}

/** POST /api/v1/ai/feedback/employee — { employee_id, cycle_id?, from?, to?, tone? } */
export async function aiFeedbackEmployee({ employee_id, cycle_id, from, to, tone = "balanced" }) {
    return fetchJson("/api/v1/ai/feedback/employee", {
        employee_id: Number(employee_id),
        ...(cycle_id ? { cycle_id: Number(cycle_id) } : {}),
        ...(from ? { from } : {}),
        ...(to ? { to } : {}),
        tone,
    });
}

/** POST /api/v1/ai/feedback/department — { department, from?, to?, tone? } */
export async function aiFeedbackDepartment({ department, from, to, tone = "balanced" }) {
    return fetchJson("/api/v1/ai/feedback/department", {
        department,
        ...(from ? { from } : {}),
        ...(to ? { to } : {}),
        tone,
    });
}

/** POST /api/v1/ai/draft-review — { employee_id?, bullets[], tone? } */
export async function aiDraftReview({ employee_id, bullets = [], tone = "balanced" }) {
    return fetchJson("/api/v1/ai/draft-review", {
        ...(employee_id ? { employee_id: Number(employee_id) } : {}),
        bullets: bullets.map((b) => String(b)),
        tone,
    });
}
export async function rankCandidatesForOpening(opening_id, body = {}) {
    const res = await api.post(`/api/v1/ai/resume/screen-opening/${opening_id}`, body);
    return res.data;
}
