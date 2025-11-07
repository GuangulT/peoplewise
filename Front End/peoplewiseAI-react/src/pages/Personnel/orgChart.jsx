// src/pages/Personnel/orgChart.jsx
import React, { useMemo, useState } from "react";
import { useQuery } from "@tanstack/react-query";
import { getDepartmentHierarchy, getDepartmentEmployees } from "../../query/departments.js";
import OrgChartTable from "../../components/Table/orgChartTable.jsx";
import InlineError from "../../components/Feedback/InlineError.jsx";

export default function OrgChart() {
    const [rootId, setRootId] = useState("");            // blank => all top-level
    const [activeDept, setActiveDept] = useState(null);  // selected department_id

    const hierarchyQ = useQuery({
        queryKey: ["dept-hierarchy", rootId || "all"],
        queryFn: () => getDepartmentHierarchy(rootId === "" ? undefined : Number(rootId)),
        staleTime: 5 * 60 * 1000,
    });

    const employeesQ = useQuery({
        queryKey: ["dept-employees", activeDept],
        queryFn: () => (activeDept ? getDepartmentEmployees(activeDept) : Promise.resolve([])),
        enabled: !!activeDept,
        staleTime: 2 * 60 * 1000,
    });

    const roots = useMemo(() => {
        const d = hierarchyQ.data;
        if (!d) return [];
        return Array.isArray(d) ? d : [d];
    }, [hierarchyQ.data]);

    return (
        <section className="space-y-4">
            <header className="flex flex-wrap items-end justify-between gap-3">
                <div>
                    <h2 className="text-xl font-semibold">Organization Chart</h2>
                    <p className="text-sm text-onSurface/70">Browse departments and drill into employees.</p>
                </div>
                <div className="flex items-center gap-2">
                    <label className="text-sm">Root Dept ID</label>
                    <input
                        className="rounded border px-2 py-1"
                        type="number"
                        placeholder="(blank for all)"
                        value={rootId}
                        onChange={(e) => setRootId(e.target.value)}
                    />
                </div>
            </header>

            <InlineError error={hierarchyQ.error} />

            {hierarchyQ.isLoading ? (
                <p>Loading hierarchy…</p>
            ) : roots.length === 0 ? (
                <div className="rounded border p-4 text-sm text-onSurface/70">No hierarchy found.</div>
            ) : (
                <OrgChartTable
                    data={roots}
                    onSelectDepartment={(id) => setActiveDept(id)}
                    onViewEmployees={(id) => setActiveDept(id)}
                />
            )}

            {/* Right now we show selected dept employees below the table; replace with a side panel if you prefer */}
            {activeDept && (
                <div className="space-y-2 rounded border p-4">
                    <h3 className="font-semibold">
                        Employees in Department #{activeDept}
                    </h3>
                    <InlineError error={employeesQ.error} />
                    {employeesQ.isLoading ? (
                        <p>Loading employees…</p>
                    ) : (employeesQ.data?.data ?? employeesQ.data ?? []).length === 0 ? (
                        <div className="text-sm text-onSurface/70">No employees found.</div>
                    ) : (
                        <ul className="divide-y">
                            {(employeesQ.data?.data ?? employeesQ.data ?? []).map((e) => (
                                <li key={e.employee_id ?? e.id} className="flex items-center justify-between py-2">
                                    <div className="space-x-2">
                                        <span className="font-medium">{e.first_name} {e.last_name}</span>
                                        <span className="text-sm text-onSurface/60">#{e.employee_id ?? e.id}</span>
                                        <span className="text-sm text-onSurface/60">{e.email}</span>
                                    </div>
                                    {/* Optionally link to profile if route exists */}
                                    <Link className="text-primary hover:underline" to={`/personnel/profile/${e.employee_id ?? e.id}`}>View</Link>
                                </li>
                            ))}
                        </ul>
                    )}
                </div>
            )}
        </section>
    );
}
