import { api } from "./client";

export const listEmployeeDocuments = (employeeId, opts) =>
    api.get(`/api/v1/employees/${employeeId}/documents`, opts);

export const uploadEmployeeDocument = async (employeeId, file, extra = {}, opts) => {
    const form = new FormData();
    form.append("file", file);
    Object.entries(extra).forEach(([k, v]) => form.append(k, v));
    // Note: your api helper should detect FormData and skip JSON headers
    return api.post(`/api/v1/employees/${employeeId}/documents`, form, opts);
};

export const getDocumentDownloadUrl = (documentId, opts) =>
    api.get(`/api/v1/documents/${documentId}/download-url`, opts);

export const deleteDocument = (documentId, opts) =>
    api.del(`/api/v1/documents/${documentId}`, opts);

/** Optional: list all docs (admin) */
export const listAllDocuments = (params = {}, opts) =>
    api.get(`/api/v1/documents/`, { ...opts, params });
