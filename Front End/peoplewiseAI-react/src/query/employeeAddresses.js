import { api } from "./client";

export const listAddresses = (employeeId, opts) =>
    api.get(`/api/v1/employees/${employeeId}/addresses`, opts);

export const createAddress = (employeeId, payload, opts) =>
    api.post(`/api/v1/employees/${employeeId}/addresses`, payload, opts);

export const getAddress = (employeeId, addressId, opts) =>
    api.get(`/api/v1/employees/${employeeId}/addresses/${addressId}`, opts);

export const updateAddress = (employeeId, addressId, patch, opts) =>
    api.patch(`/api/v1/employees/${employeeId}/addresses/${addressId}`, patch, opts);

export const deleteAddress = (employeeId, addressId, opts) =>
    api.delete(`/api/v1/employees/${employeeId}/addresses/${addressId}`, opts);

export const makePrimaryAddress = (employeeId, addressId, opts) =>
    api.post(
        `/api/v1/employees/${employeeId}/addresses/${addressId}/make-primary`,
        {},
        opts
    );
