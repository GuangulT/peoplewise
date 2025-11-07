import { api } from "./client";

export const listEmergencyContacts = (employeeId, opts) =>
    api.get(`/api/v1/employees/${employeeId}/emergency-contacts`, opts);

export const createEmergencyContact = (employeeId, payload, opts) =>
    api.post(`/api/v1/employees/${employeeId}/emergency-contacts`, payload, opts);

export const getEmergencyContact = (employeeId, contactId, opts) =>
    api.get(`/api/v1/employees/${employeeId}/emergency-contacts/${contactId}`, opts);

export const updateEmergencyContact = (employeeId, contactId, patch, opts) =>
    api.patch(
        `/api/v1/employees/${employeeId}/emergency-contacts/${contactId}`,
        patch,
        opts
    );

export const deleteEmergencyContact = (employeeId, contactId, opts) =>
    api.delete(`/api/v1/employees/${employeeId}/emergency-contacts/${contactId}`, opts);

export const makePrimaryEmergencyContact = (employeeId, contactId, opts) =>
    api.post(
        `/api/v1/employees/${employeeId}/emergency-contacts/${contactId}/make-primary`,
        {},
        opts
    );
