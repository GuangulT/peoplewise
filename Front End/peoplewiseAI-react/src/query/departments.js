// src/query/departments.js
import { authFetch } from "./auth.js";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000";
const BASE = `${API}/api/v1/departments`;

// small helper to add query params
const withParams = (url, params = {}) => {
    const u = new URL(url);
    Object.entries(params).forEach(([k, v]) => {
        if (v !== undefined && v !== null && v !== "") u.searchParams.set(k, String(v));
    });
    return u.toString();
};

// uniform response parser that returns `data` when present
const parse = async (res, fallbackMsg) => {
    const text = await res.text();
    let payload = text;
    try { payload = JSON.parse(text); } catch { }
    if (!res.ok) {
        const msg = payload?.detail || payload?.message || String(payload) || fallbackMsg;
        throw new Error(msg);
    }
    // many endpoints wrap the result in { success, message, data }
    return payload?.data ?? payload;
};

/** -------------------- CRUD & queries -------------------- **/

// GET /api/v1/departments/?parent_id=&page=&limit=&sort=
export async function listDepartments({ parent_id, page = 1, limit = 20, sort } = {}) {
    const url = withParams(`${BASE}/`, { parent_id, page, limit, sort });
    const res = await authFetch(url);
    return parse(res, "Failed to load departments");
}

// GET /api/v1/departments/hierarchy?root_department_id=
export async function getDepartmentHierarchy(root_department_id) {
    const url = withParams(`${BASE}/hierarchy`, { root_department_id });
    const res = await authFetch(url);
    return parse(res, "Failed to load department hierarchy");
}

// GET /api/v1/departments/{department_id}
export async function getDepartment(department_id) {
    const res = await authFetch(`${BASE}/${department_id}`);
    return parse(res, "Failed to load department");
}

// POST /api/v1/departments/
export async function createDepartment(values) {
    const res = await authFetch(`${BASE}/`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(values),
    });
    return parse(res, "Failed to create department");
}

// PATCH /api/v1/departments/{department_id}
export async function updateDepartment(department_id, values) {
    const res = await authFetch(`${BASE}/${department_id}`, {
        method: "PATCH",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify(values),
    });
    return parse(res, "Failed to update department");
}

// DELETE /api/v1/departments/{department_id}
export async function deleteDepartment(department_id) {
    const res = await authFetch(`${BASE}/${department_id}`, { method: "DELETE" });
    await parse(res, "Failed to delete department");
    return true;
}

// GET /api/v1/departments/{department_id}/employees
export async function getDepartmentEmployees(department_id) {
    const res = await authFetch(`${BASE}/${department_id}/employees`);
    return parse(res, "Failed to load department employees");
}

// POST /api/v1/departments/{department_id}/assign-manager?employee_id=
export async function assignDepartmentManager(department_id, employee_id) {
    const url = withParams(`${BASE}/${department_id}/assign-manager`, { employee_id });
    const res = await authFetch(url, { method: "POST" });
    return parse(res, "Failed to assign department manager");
}
