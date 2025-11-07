// src/query/leave.js
import api from "./client.js";

/* ---------- Leave Requests ---------- */

export const getLeaveBalances = listLeaveBalances;
export const getLeavePolicies = listLeavePolicies;
export const getHolidays = listHolidays;
export const getLeaveRequests = listLeaveRequests;


export async function listLeaveRequests(params = {}) {
    const { page = 1, limit = 20, employee_id, status } = params;
    const res = await api.get("/api/v1/leave-requests/", {
        params: { page, limit, employee_id, status },
    });
    return res.data;
}

export async function createLeaveRequest(payload) {
    // { employee_id, leave_type_id, start_date, end_date, part_day?, days_requested, reason? }
    const res = await api.post("/api/v1/leave-requests/", payload);
    return res.data;
}

export async function updateLeaveRequest(leave_request_id, payload) {
    const res = await api.patch(`/api/v1/leave-requests/${leave_request_id}`, payload);
    return res.data;
}

export async function approveLeaveRequest(leave_request_id, approver_id) {
    const res = await api.post(
        `/api/v1/leave-requests/${leave_request_id}/approve`,
        null,
        { params: { approver_id } }
    );
    return res.data;
}

export async function rejectLeaveRequest(leave_request_id) {
    const res = await api.post(`/api/v1/leave-requests/${leave_request_id}/reject`);
    return res.data;
}

export async function cancelLeaveRequest(leave_request_id) {
    const res = await api.post(`/api/v1/leave-requests/${leave_request_id}/cancel`);
    return res.data;
}

/* ---------- Balances ---------- */

export async function listLeaveBalances(employee_id) {
    const res = await api.get(`/api/v1/leave-balances/${employee_id}`);
    return res.data;
}

export async function updateLeaveBalance(balance_id, payload) {
    const res = await api.patch(`/api/v1/leave-balances/${balance_id}`, payload);
    return res.data;
}

export async function accrueLeave(employee_id, leave_type_id) {
    const res = await api.post(`/api/v1/leave-balances/${employee_id}/accrue/${leave_type_id}`);
    return res.data;
}

/* ---------- Policies ---------- */

export async function listLeavePolicies() {
    const res = await api.get("/api/v1/leave-policies/");
    return res.data;
}

export async function listLeaveTypes(params = {}) {
    const res = await api.get("/api/v1/leave-types", { params });
    return res.data;
}

export async function createLeavePolicy(payload) {
    const res = await api.post("/api/v1/leave-policies/", payload);
    return res.data;
}

export async function updateLeavePolicy(policy_id, payload) {
    const res = await api.patch(`/api/v1/leave-policies/${policy_id}`, payload);
    return res.data;
}

export async function deleteLeavePolicy(policy_id) {
    const res = await api.delete(`/api/v1/leave-policies/${policy_id}`);
    return res.data;
}

/* ---------- Holidays ---------- */

export async function listHolidays(params = {}) {
    const res = await api.get("/api/v1/holidays/", { params });
    return res.data;
}

export async function createHoliday(payload) {
    const res = await api.post("/api/v1/holidays/", payload);
    return res.data;
}

export async function updateHoliday(holiday_id, payload) {
    const res = await api.patch(`/api/v1/holidays/${holiday_id}`, payload);
    return res.data;
}

export async function deleteHoliday(holiday_id) {
    const res = await api.delete(`/api/v1/holidays/${holiday_id}`);
    return res.data;
}
