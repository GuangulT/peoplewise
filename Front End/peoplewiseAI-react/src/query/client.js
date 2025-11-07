// src/query/client.js
import axios from "axios";

// Prefer VITE_API_URL for historical usage in the codebase, fall back to
// VITE_API_BASE_URL, and default to the host (no '/api/v1' suffix).
const baseURL = (
    import.meta.env.VITE_API_URL || import.meta.env.VITE_API_BASE_URL || "http://127.0.0.1:8000"
).replace(/\/+$/, "");

const api = axios.create({
    baseURL,
    withCredentials: false,
    headers: {
        "Content-Type": "application/json",
    },
});

// Optional: attach auth token if you store it in localStorage
api.interceptors.request.use((config) => {
    // Try the modern access token key, fall back to older `auth_token` if present.
    const token = localStorage.getItem("access_token") || localStorage.getItem("auth_token");
    if (token) config.headers.Authorization = `Bearer ${token}`;
    return config;
});

export { api };         // named export
export default api;     // <-- default export (fixes your error)
