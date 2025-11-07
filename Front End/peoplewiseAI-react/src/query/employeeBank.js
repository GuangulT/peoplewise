import { api } from "./client";

export const listBankAccounts = (employeeId, opts) =>
    api.get(`/api/v1/employees/${employeeId}/bank-accounts`, opts);

export const createBankAccount = (employeeId, payload, opts) =>
    api.post(`/api/v1/employees/${employeeId}/bank-accounts`, payload, opts);

export const getBankAccount = (employeeId, accountId, opts) =>
    api.get(`/api/v1/employees/${employeeId}/bank-accounts/${accountId}`, opts);

export const updateBankAccount = (employeeId, accountId, patch, opts) =>
    api.patch(
        `/api/v1/employees/${employeeId}/bank-accounts/${accountId}`,
        patch,
        opts
    );

export const deleteDocument = (documentId, opts) =>
    api.delete(`/api/v1/documents/${documentId}`, opts);
export const makePrimaryBankAccount = (employeeId, accountId, opts) =>
    api.post(
        `/api/v1/employees/${employeeId}/bank-accounts/${accountId}/make-primary`,
        {},
        opts
    );
