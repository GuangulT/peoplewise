// src/query/employees.js
import { authFetch } from "./auth.js";
const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

// IMPORTANT: include the second "employees" here once.
const EMP_BASE = `${API}/api/v1/employees/employees`;

const withParams = (url, params = {}) => {
    const u = new URL(url);
    Object.entries(params).forEach(([k, v]) => {
        if (v !== undefined && v !== null && v !== "") u.searchParams.set(k, String(v));
    });
    return u.toString();
};

const parse = async (res, fallbackMsg) => {
    const text = await res.text();
    let payload = text;
    try { payload = JSON.parse(text); } catch { }
    if (!res.ok) throw new Error(payload?.detail || payload?.message || String(payload) || fallbackMsg);
    return payload?.data ?? payload;
};

// LIST: GET /api/v1/employees/employees/?page=&limit=&sort=
export async function getEmployees(page = 1, limit = 20, sort, filters = {}) {
    const url = withParams(`${EMP_BASE}/`, { page, limit, sort, ...filters });
    const res = await authFetch(url);
    return parse(res, "Failed to load employees");
}

// SEARCH: GET /api/v1/employees/employees/search
export async function searchEmployees({ q, page = 1, limit = 20, ...filters }) {
    const url = withParams(`${EMP_BASE}/search`, { q, page, limit, ...filters });
    const res = await authFetch(url);
    return parse(res, "Employee search failed");
}

// CREATE: POST /api/v1/employees/employees/
export async function createEmployee(values) {
    const res = await authFetch(`${EMP_BASE}/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(values),
    });
    return parse(res, "Failed to create employee");
}

// READ ONE: GET /api/v1/employees/employees/{employee_id}
export async function getEmployee(employeeId) {
    const res = await authFetch(`${EMP_BASE}/${employeeId}`);
    return parse(res, "Failed to load employee");
}

// UPDATE: PATCH /api/v1/employees/employees/{employee_id}
export async function updateEmployee(employeeId, values) {
    const res = await authFetch(`${EMP_BASE}/${employeeId}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(values),
    });
    return parse(res, "Failed to update employee");
}

// DELETE: DELETE /api/v1/employees/employees/{employee_id}
export async function deleteEmployee(employeeId) {
    const res = await authFetch(`${EMP_BASE}/${employeeId}`, { method: "DELETE" });
    await parse(res, "Failed to delete employee");
    return true;
}

/** Addresses */
export * from "./employeeAddresses";
/** Emergency Contacts */
export * from "./employeeContacts";
/** Bank Accounts */
export * from "./employeeBank";
/** Documents */
export * from "./documents";


export async function getEmployeeById(id) {
    const res = await authFetch(`${API}/api/v1/employees/employees/${id}`);
    const text = await res.text();
    let payload = text;
    try { payload = JSON.parse(text); } catch { }
    if (!res.ok) throw new Error(payload?.detail || payload?.message || "Failed to load employee");
    return payload?.data ?? payload;
}
