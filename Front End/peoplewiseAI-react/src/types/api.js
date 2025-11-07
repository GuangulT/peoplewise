// src/types/api.js

// Central API base for non-query modules (query/* already defines its own)
export const API_BASE = import.meta.env.VITE_API_URL || "http://localhost:8000";

/**
 * Build a full API URL from a relative path.
 * @param {string} path - e.g., "/api/v1/users"
 * @returns {string}
 */
export function apiUrl(path) {
    if (!path.startsWith("/")) path = "/" + path;
    return `${API_BASE}${path}`;
}

/**
 * @typedef {Object} User
 * @property {string} id
 * @property {string} email
 * @property {boolean} is_superuser
 * @property {string[]} [roles] - client-computed: always includes "user", adds "admin" if is_superuser
 */

/**
 * @typedef {Object} LoginResponse
 * @property {string} access_token
 * @property {string} [refresh_token]
 * @property {string} token_type
 */

/**
 * Minimal error shape from FastAPI
 * @typedef {Object} ApiError
 * @property {string} [detail]
 * @property {string} [message]
 */

export default {};
