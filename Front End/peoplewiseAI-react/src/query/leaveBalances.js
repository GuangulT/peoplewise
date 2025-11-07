import { api } from "./client.js";

export async function getBalances(employeeId){ return api.get(`/api/v1/leave-balances/${employeeId}`).then(r=>r.data); }
export async function updateBalance(balanceId, payload){ return api.patch(`/api/v1/leave-balances/${balanceId}`, payload).then(r=>r.data); }
export async function accrue(employeeId, leaveTypeId){ return api.post(`/api/v1/leave-balances/${employeeId}/accrue/${leaveTypeId}`).then(r=>r.data); }
