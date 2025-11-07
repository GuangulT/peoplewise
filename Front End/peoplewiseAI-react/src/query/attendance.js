// Front End/peoplewiseAI-react/src/api/attendance.js
import { getAuthHeaders, refresh } from "./auth.js";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

async function doFetch(url, opts) {
    const res = await fetch(url, opts);
    let json = null;
    try { json = await res.json(); } catch { /* non-JSON or empty */ }

    if (!res.ok) {
        const msg = json?.detail || json?.message || `${res.status} ${res.statusText}`;
        const err = new Error(msg);
        err.status = res.status;
        err.body = json;
        throw err;
    }
    // Support both raw list and { data: [...] }
    return json?.data ?? json ?? [];
}

export async function fetchAttendanceSummary(params = {}) {
    // sensible defaults
    const q = { group: "day", ...params };

    const qs = new URLSearchParams(
        Object.fromEntries(Object.entries(q).filter(([, v]) => v !== "" && v != null))
    );
    const url = `${API}/api/v1/attendance/summary${qs.toString() ? `?${qs}` : ""}`;

    const opts = {
        headers: { ...getAuthHeaders() },
        // you only need credentials if the API uses cookies; safe to leave
        credentials: "include",
    };

    try {
        return await doFetch(url, opts);
    } catch (e) {
        // If token expired, try one refresh → retry once
        if (e.status === 401) {
            try {
                await refresh();
                return await doFetch(url, {
                    ...opts,
                    headers: { ...getAuthHeaders() }, // headers after refresh
                });
            } catch {
                throw new Error("Unauthorized");
            }
        }
        // Convert driver-y messages to a friendly one for the widget
        if (/could not determine data type of parameter/i.test(String(e.message))) {
            throw new Error("Server couldn’t infer filter types — try adding a date range.");
        }
        throw e;
    }
}
