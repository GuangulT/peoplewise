const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const token = () => localStorage.getItem("access_token");

function headers(extra = {}) {
    return {
        Accept: "application/json",
        "Content-Type": "application/json",
        ...(token() ? { Authorization: `Bearer ${token()}` } : {}),
        ...extra,
    };
}

export async function get(url) {
    const r = await fetch(url, { headers: headers(), credentials: "include" });
    const j = await r.json().catch(() => null);
    if (!r.ok) throw new Error(j?.detail || j?.message || `${r.status} ${r.statusText}`);
    return j;
}

export async function post(url, body) {
    const r = await fetch(url, {
        method: "POST",
        headers: headers(),
        credentials: "include",
        body: JSON.stringify(body),
    });
    const j = await r.json().catch(() => null);
    if (!r.ok) throw new Error(j?.detail || j?.message || `${r.status} ${r.statusText}`);
    return j;
}

// examples you can call in each page:
export const fetchPerfSummary = (q) =>
    get(`${API}/api/v1/perf-analytics/summary?${new URLSearchParams(q)}`);

export const fetchRatingDistribution = (q) =>
    get(`${API}/api/v1/perf-analytics/distribution?${new URLSearchParams(q)}`);

export const fetchAIFeedback = (prompt, q) =>
    post(`${API}/api/v1/ai/feedback?${new URLSearchParams(q)}`, { prompt });
