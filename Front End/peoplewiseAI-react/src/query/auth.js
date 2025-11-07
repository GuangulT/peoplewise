/* eslint-disable no-unused-vars */
// src/query/auth.js

// ---- Config ---------------------------------------------------------------
const API = import.meta.env.VITE_API_URL || "http://localhost:8000";
const USE_MOCK = import.meta.env.VITE_MOCK === "true";

const ACCESS_KEY = "access_token";
const REFRESH_KEY = "refresh_token";

// ---- Token helpers --------------------------------------------------------
let accessToken = localStorage.getItem(ACCESS_KEY);
let refreshToken = localStorage.getItem(REFRESH_KEY);

export const setTokens = (access, refresh) => {
    accessToken = access || null;
    refreshToken = refresh || null;

    if (access) localStorage.setItem(ACCESS_KEY, access);
    else localStorage.removeItem(ACCESS_KEY);

    if (refresh) localStorage.setItem(REFRESH_KEY, refresh);
    else localStorage.removeItem(REFRESH_KEY);
};

export function getAuthHeaders() {
    const token = localStorage.getItem(ACCESS_KEY);
    return token ? { Authorization: `Bearer ${token}` } : {};
}

// ---- Core auth calls ------------------------------------------------------
export async function login(email, password) {
    // FastAPI's OAuth2PasswordRequestForm expects x-www-form-urlencoded
    const res = await fetch(`${API}/api/v1/auth/login`, {
        method: "POST",
        headers: {
            "Content-Type": "application/x-www-form-urlencoded",
            Accept: "application/json",
        },
        credentials: "include",
        body: new URLSearchParams({ username: email, password }),
    });

    let data = null;
    try {
        data = await res.json();
    } catch {
        // ignore json parse error
    }

    if (!res.ok) {
        throw new Error(data?.message || data?.detail || "Login failed");
    }

    setTokens(data.access_token, data.refresh_token);
    return data;
}

export async function logout() {
    try {
        await fetch(`${API}/api/v1/auth/logout`, {
            method: "POST",
            headers: { ...getAuthHeaders(), Accept: "application/json" },
            credentials: "include",
        });
    } finally {
        setTokens(null, null);
    }
}

export async function refresh() {
    if (!refreshToken) throw new Error("No refresh token available");

    // If your backend accepts body form/json instead, adjust here:
    const url = new URL(`${API}/api/v1/auth/refresh`);
    url.searchParams.set("refresh_token", refreshToken);

    const res = await fetch(url, {
        method: "POST",
        headers: { Accept: "application/json" },
        credentials: "include",
    });

    let data = null;
    try {
        data = await res.json();
    } catch {
        // ignore
    }

    if (!res.ok) {
        throw new Error(data?.message || data?.detail || "Failed to refresh token");
    }

    setTokens(data.access_token, data.refresh_token ?? refreshToken);
    return data.access_token;
}

// ---- Authenticated fetch with auto-refresh-once ---------------------------
/**
 * authFetch wraps fetch with:
 *  - Bearer token header
 *  - credentials: 'include' (if you’re also using cookies)
 *  - on 401: tries one token refresh then retries once
 */
export async function authFetch(input, init = {}, { retryOn401 = true } = {}) {
    const cfg = {
        credentials: "include",
        ...init,
        headers: {
            Accept: "application/json",
            ...(init.headers || {}),
            ...getAuthHeaders(),
        },
    };

    let res = await fetch(input, cfg);

    if (res.status === 401 && retryOn401 && refreshToken) {
        try {
            await refresh();
            // retry with fresh Authorization header
            const cfg2 = {
                ...cfg,
                headers: { ...cfg.headers, ...getAuthHeaders() },
            };
            res = await fetch(input, cfg2);
        } catch {
            // fall through and let caller handle 401
        }
    }

    return res;
}

// ---- getMe / identity -----------------------------------------------------
export async function getMe() {
    if (USE_MOCK) {
        // Simulate an authenticated admin user
        return {
            id: "mock",
            email: "mock@peoplewise.ai",
            is_superuser: true,
            roles: ["user", "admin"],
        };
    }

    // Try once; if 401 and we have a refresh, authFetch will refresh and retry
    const r = await authFetch(`${API}/api/v1/users/me`);

    if (!r.ok) {
        // Uniform error message upstream (AuthGuard etc.)
        throw new Error("Not authenticated");
    }

    const data = await r.json();

    // Compose roles for the frontend
    const roles = ["user", ...(data.is_superuser ? ["admin"] : [])];
    return { ...data, roles };
}

/*
Notes:
- All "who am I" calls go to /api/v1/users/me.
- You're currently using both localStorage tokens and cookies (credentials: 'include').
  That’s fine; the Authorization header is the primary auth. Cookies can carry refresh sessions if your API sets them.
- Use `authFetch` for any protected resource under src/query/* to get automatic refresh-once behavior.
*/
