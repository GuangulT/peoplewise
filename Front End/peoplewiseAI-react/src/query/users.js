// src/query/users.js
import { authFetch } from "./auth.js";
const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

// ✅ Get current user
export async function getMe() {
    const res = await authFetch(`${API}/api/v1/users/me`);
    if (!res.ok) throw new Error("Failed to fetch current user");
    return res.json();
}

// ✅ Update current user info (PATCH)
export async function updateMe(payload) {
    const res = await authFetch(`${API}/api/v1/users/me`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(payload),
    });
    if (!res.ok) throw new Error("Failed to update user info");
    return res.json();
}

// Existing
export async function listUsers() {
    const res = await authFetch(`${API}/api/v1/users`);
    if (!res.ok) throw new Error("Failed to load users");
    return res.json();
}
