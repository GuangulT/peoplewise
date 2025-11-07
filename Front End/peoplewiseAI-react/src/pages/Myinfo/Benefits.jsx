import React, { useEffect, useState } from "react";
import { useEmployee } from "../../layout/myinfoLayout.jsx";
import { listPlans, listEnrollments } from "../../query/benefits.js";

const arr = (x) =>
    Array.isArray(x) ? x
        : Array.isArray(x?.items) ? x.items
            : Array.isArray(x?.data?.items) ? x.data.items
                : Array.isArray(x?.data) ? x.data
                    : [];

export default function BenefitsPage() {
    const { employeeId } = useEmployee();
    const [plans, setPlans] = useState([]);
    const [enrollments, setEnrollments] = useState([]);
    const [err, setErr] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        let on = true;
        (async () => {
            setLoading(true);
            setErr(null);
            try {
                // Calls /api/v1/benefits/plans using authFetch + VITE_API_URL
                const plansJson = await listPlans({ offset: 0, limit: 50 });
                if (!on) return;
                // Your swagger shows { total, items: [...] }
                setPlans(arr(plansJson) || arr(plansJson?.data) || plansJson?.items || []);

                // enrollment call (backend endpoint implemented)
                if (employeeId) {
                    try {
                        const ej = await listEnrollments(employeeId);
                        if (!on) return;
                        setEnrollments(arr(ej) || ej || []);
                    } catch (e) {
                        // keep enrollments empty if not authorized or endpoint missing
                    }
                }
            } catch (e) {
                setErr(e);
            } finally {
                setLoading(false);
            }
        })();
        return () => { on = false; };
    }, [employeeId]);

    if (loading) return <p>Loading…</p>;
    return (
        <section className="space-y-6">
            <h2 className="text-xl font-semibold">Benefits</h2>
            {err && <p className="text-red-600">Error: {String(err.message || err)}</p>}

            <div className="rounded-xl border p-4">
                <h3 className="font-medium mb-2">Available Plans</h3>
                {plans.length === 0 ? (
                    <p className="text-sm text-slate-500">No plans.</p>
                ) : (
                    <ul className="list-disc pl-5 space-y-1">
                        {plans.map((p) => (
                            <li key={p.plan_id ?? p.id}>
                                {p.plan_name || p.name || "Untitled Plan"}{" "}
                                {p.category ? <em className="text-slate-500">({p.category})</em> : null}
                            </li>
                        ))}
                    </ul>
                )}
            </div>

            <div className="rounded-xl border p-4">
                <h3 className="font-medium mb-2">My Enrollments</h3>
                {enrollments.length === 0 ? (
                    <p className="text-sm text-slate-500">No enrollments.</p>
                ) : (
                    <ul className="list-disc pl-5 space-y-1">
                        {enrollments.map((en) => (
                            <li key={en.enrollment_id || `${en.plan_id}-${en.employee_id}`}>
                                {en.plan_name || `Plan #${en.plan_id}`} — {en.status || "active"}
                            </li>
                        ))}
                    </ul>
                )}
            </div>
        </section>
    );
}
