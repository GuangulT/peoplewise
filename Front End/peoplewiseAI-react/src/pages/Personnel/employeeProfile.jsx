// src/pages/Personnel/employeeProfile.jsx
import React from "react";
import { useParams } from "react-router-dom";
import { useQuery } from "@tanstack/react-query";
import InlineError from "../../components/Feedback/InlineError.jsx";
import { getEmployeeById } from "../../query/employees.js";

/**
 * Make sure you have this in src/query/employees.js:
 * 
 * export async function getEmployeeById(id) {
 *   const API = import.meta.env.VITE_API_URL || "http://localhost:8000";
 *   const res = await authFetch(`${API}/api/v1/employees/employees/${id}`);
 *   const text = await res.text();
 *   let payload = text;
 *   try { payload = JSON.parse(text); } catch {}
 *   if (!res.ok) throw new Error(payload?.detail || payload?.message || "Failed to load employee");
 *   return payload?.data ?? payload;
 * }
 */

export default function EmployeeProfile() {
    const { employeeId } = useParams();

    const q = useQuery({
        queryKey: ["employee", employeeId],
        queryFn: () => getEmployeeById(employeeId),
        enabled: !!employeeId,
        staleTime: 2 * 60 * 1000,
    });

    const emp = q.data;

    return (
        <section className="space-y-4">
            <header className="flex items-center justify-between">
                <div>
                    <h1 className="text-2xl font-semibold">Employee Profile</h1>
                    <p className="text-sm text-onSurface/70">Employee ID: {employeeId}</p>
                </div>
            </header>

            <InlineError error={q.error} />

            {q.isLoading ? (
                <p>Loading…</p>
            ) : !emp ? (
                <div className="rounded border p-4 text-sm text-onSurface/70">
                    Employee not found.
                </div>
            ) : (
                <>
                    {/* Overview card */}
                    <div className="grid gap-4 sm:grid-cols-2 lg:grid-cols-3">
                        <div className="rounded border p-4">
                            <h3 className="mb-2 font-semibold">Identity</h3>
                            <div className="space-y-1 text-sm">
                                <div><span className="text-onSurface/60">Name:</span> {emp.first_name} {emp.last_name}</div>
                                <div><span className="text-onSurface/60">Email:</span> {emp.email ?? "—"}</div>
                                <div><span className="text-onSurface/60">Phone:</span> {emp.phone ?? "—"}</div>
                                <div><span className="text-onSurface/60">DOB:</span> {emp.date_of_birth ?? "—"}</div>
                                <div><span className="text-onSurface/60">SSN:</span> {emp.ssn ?? "—"}</div>
                            </div>
                        </div>

                        <div className="rounded border p-4">
                            <h3 className="mb-2 font-semibold">Employment</h3>
                            <div className="space-y-1 text-sm">
                                <div><span className="text-onSurface/60">Hire Date:</span> {emp.hire_date ?? "—"}</div>
                                <div><span className="text-onSurface/60">Department:</span> {emp.department?.dept_name ?? "—"} (#{emp.department?.department_id ?? emp.department_id ?? "—"})</div>
                                <div><span className="text-onSurface/60">Job:</span> {emp.job?.job_title ?? "—"} (#{emp.job?.job_id ?? emp.job_id ?? "—"})</div>
                                <div><span className="text-onSurface/60">Manager:</span> {emp.manager ? `${emp.manager.first_name} ${emp.manager.last_name}` : "—"}</div>
                            </div>
                        </div>

                        <div className="rounded border p-4">
                            <h3 className="mb-2 font-semibold">Compensation</h3>
                            <div className="space-y-1 text-sm">
                                <div><span className="text-onSurface/60">Current Salary:</span> {emp.current_salary != null ? `$${emp.current_salary.toLocaleString()}` : "—"}</div>
                            </div>
                        </div>
                    </div>

                    {/* Stubs for future tabs/sections */}
                    <div className="grid gap-4 lg:grid-cols-2">
                        <div className="rounded border p-4">
                            <h3 className="mb-2 font-semibold">Documents</h3>
                            <p className="text-sm text-onSurface/70">Connect to documents endpoint to list and upload files.</p>
                        </div>
                        <div className="rounded border p-4">
                            <h3 className="mb-2 font-semibold">Leave</h3>
                            <p className="text-sm text-onSurface/70">Show balances and recent requests.</p>
                        </div>
                        <div className="rounded border p-4">
                            <h3 className="mb-2 font-semibold">Performance</h3>
                            <p className="text-sm text-onSurface/70">Last rating, objectives, recent reviews.</p>
                        </div>
                        <div className="rounded border p-4">
                            <h3 className="mb-2 font-semibold">Compliance</h3>
                            <p className="text-sm text-onSurface/70">Work authorizations & certifications.</p>
                        </div>
                    </div>
                </>
            )}
        </section>
    );
}
