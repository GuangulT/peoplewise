import { authFetch } from "./auth.js";
const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

/** Effective compensation (base + allowances - deductions) */
export const getEffectiveCompensation = (employeeId, opts) =>
    api.get(`/api/v1/salaries/${employeeId}/effective`, opts);
