// src/pages/Myinfo/Leave.jsx
import React, { useEffect, useState } from "react";
import { useEmployee } from "../../layout/myinfoLayout.jsx";
import {
    getLeaveBalances,
    listLeaveRequests,
    createLeaveRequest,
    cancelLeaveRequest,
    listHolidays,
    listLeavePolicies,
    listLeaveTypes,
} from "../../query/leave.js";

// Normalize API responses to an array. The backend sometimes returns
// - an array directly: [...]
// - a wrapped object: { data: [...] }
// - a pagination envelope: { items: [...] } or { data: { items: [...] } }
const arr = (r) => {
    if (!r) return [];
    if (Array.isArray(r)) return r;
    if (Array.isArray(r.items)) return r.items;
    if (Array.isArray(r.data)) return r.data;
    if (r.data && Array.isArray(r.data.items)) return r.data.items;
    return [];
};

export default function MyInfoLeave() {
    const { employeeId } = useEmployee();
    const [balances, setBalances] = useState([]);
    const [requests, setRequests] = useState([]);
    const [policies, setPolicies] = useState([]);
    const [holidays, setHolidays] = useState([]);
    const [types, setTypes] = useState([]);
    const [policyFilterType, setPolicyFilterType] = useState("");
    const [form, setForm] = useState({ leave_type_id: "", start_date: "", end_date: "", days_requested: 1, reason: "" });
    const [err, setErr] = useState(null);
    const [loading, setLoading] = useState(true);

    useEffect(() => {
        let on = true;
        (async () => {
            setLoading(true);
            try {
                const [balRes, reqRes, polRes, holRes, typesRes] = await Promise.all([
                    getLeaveBalances(employeeId),
                    listLeaveRequests({ employee_id: employeeId }),
                    listLeavePolicies({ limit: 100 }),
                    listHolidays({ limit: 100 }),
                    listLeaveTypes(),
                ]);
                if (!on) return;
                setBalances(arr(balRes));
                setRequests(arr(reqRes));
                setPolicies(arr(polRes));
                setHolidays(arr(holRes));
                setTypes(arr(typesRes));
            } catch (e) {
                if (on) setErr(e);
            } finally {
                if (on) setLoading(false);
            }
        })();
        return () => {
            on = false;
        };
    }, [employeeId]);

    async function handleCancel(reqId) {
        try {
            await cancelLeaveRequest(reqId);
            // refresh
            const r = await listLeaveRequests({ employee_id: employeeId });
            setRequests(arr(r));
        } catch (e) {
            setErr(e);
        }
    }

    function calcDays(start, end) {
        try {
            if (!start || !end) return 0;
            const s = new Date(start);
            const e = new Date(end);
            const ms = e - s;
            if (isNaN(ms) || ms < 0) return 0;
            return Math.floor(ms / (1000 * 60 * 60 * 24)) + 1;
        } catch {
            return 0;
        }
    }

    async function handleSubmit(e) {
        e.preventDefault();
        setErr(null);
        try {
            const payload = {
                employee_id: employeeId,
                leave_type_id: Number(form.leave_type_id),
                start_date: form.start_date,
                end_date: form.end_date,
                days_requested: Number(form.days_requested) || calcDays(form.start_date, form.end_date),
                reason: form.reason || undefined,
            };
            await createLeaveRequest(payload);
            // refresh requests and balances
            const r = await listLeaveRequests({ employee_id: employeeId });
            setRequests(arr(r));
            const b = await getLeaveBalances(employeeId);
            setBalances(arr(b));
            // reset form
            setForm({ leave_type_id: "", start_date: "", end_date: "", days_requested: 1, reason: "" });
        } catch (err) {
            setErr(err);
        }
    }

    if (loading) return <p>Loading…</p>;
    if (err) return <p className="text-red-600">Error: {String(err.message || err)}</p>;

    function fmtDate(d) {
        try {
            if (!d) return "";
            const dt = new Date(d);
            return dt.toLocaleDateString();
        } catch {
            return d;
        }
    }

    function groupBy(arr = [], keyFn) {
        return arr.reduce((acc, it) => {
            const k = keyFn(it) || "__none__";
            if (!acc[k]) acc[k] = [];
            acc[k].push(it);
            return acc;
        }, {});
    }

    function fmtMonth(d) {
        try {
            if (!d) return "";
            const dt = new Date(d);
            return dt.toLocaleString(undefined, { month: "long", year: "numeric" });
        } catch {
            return d;
        }
    }

    return (
        <section className="space-y-8">
            <div>
                <h2 className="text-xl font-semibold mb-2">Leave Balances</h2>
                {balances.length === 0 ? (
                    <p className="text-slate-600">No leave balances.</p>
                ) : (
                    <ul className="space-y-2">
                        {balances.map((b) => (
                            <li key={b.leave_type_id || b.id} className="rounded border p-3">
                                <div className="font-medium">{b.leave_type_name || b.type_name || "Leave"}</div>
                                <div className="text-sm text-slate-600">Balance: {b.balance ?? b.hours ?? 0}</div>
                            </li>
                        ))}
                    </ul>
                )}
            </div>

            <div>
                <h2 className="text-xl font-semibold mb-2">My Requests</h2>
                {requests.length === 0 ? (
                    <p className="text-slate-600">No leave requests.</p>
                ) : (
                    <ul className="space-y-2">
                        {requests.map((r) => (
                            <li key={r.leave_request_id || r.id} className="rounded border p-3 flex items-center justify-between">
                                <div>
                                    <div className="font-medium">{r.leave_type_name || r.type || "Leave"}</div>
                                    <div className="text-sm text-slate-600">
                                        {r.start_date} → {r.end_date} • {r.status}
                                    </div>
                                </div>
                                {r.status === "pending" && (
                                    <button
                                        className="rounded border px-3 py-1 text-sm hover:bg-slate-50"
                                        onClick={() => handleCancel(r.leave_request_id || r.id)}
                                    >
                                        Cancel
                                    </button>
                                )}
                            </li>
                        ))}
                    </ul>
                )}

                <div className="mt-4 rounded border p-4">
                    <h3 className="font-medium mb-2">Submit a Leave Request</h3>
                    <form onSubmit={handleSubmit} className="space-y-3">
                        <div>
                            <label className="block text-sm">Leave type</label>
                            <select
                                className="mt-1 w-full border rounded px-2 py-1"
                                value={form.leave_type_id}
                                onChange={(ev) => setForm({ ...form, leave_type_id: ev.target.value })}
                                required
                            >
                                <option value="">Select a leave type</option>
                                {types.length > 0
                                    ? types.map((t) => (
                                          <option key={t.leave_type_id || t.id} value={t.leave_type_id || t.id}>
                                              {t.name || t.leave_type_name || `Type ${t.leave_type_id || t.id}`}
                                          </option>
                                      ))
                                    : policies.map((p) => (
                                          <option key={p.leave_policy_id || p.id} value={p.leave_type_id}>
                                              {p.name || `Type ${p.leave_type_id}`}
                                          </option>
                                      ))}
                            </select>
                        </div>

                        <div className="grid grid-cols-2 gap-2">
                            <div>
                                <label className="block text-sm">Start date</label>
                                <input
                                    type="date"
                                    className="mt-1 w-full border rounded px-2 py-1"
                                    value={form.start_date}
                                    onChange={(ev) => {
                                        const next = { ...form, start_date: ev.target.value };
                                        next.days_requested = calcDays(next.start_date, next.end_date) || next.days_requested;
                                        setForm(next);
                                    }}
                                    required
                                />
                            </div>
                            <div>
                                <label className="block text-sm">End date</label>
                                <input
                                    type="date"
                                    className="mt-1 w-full border rounded px-2 py-1"
                                    value={form.end_date}
                                    onChange={(ev) => {
                                        const next = { ...form, end_date: ev.target.value };
                                        next.days_requested = calcDays(next.start_date, next.end_date) || next.days_requested;
                                        setForm(next);
                                    }}
                                    required
                                />
                            </div>
                        </div>

                        <div>
                            <label className="block text-sm">Days requested</label>
                            <input
                                type="number"
                                min="0"
                                className="mt-1 w-32 border rounded px-2 py-1"
                                value={form.days_requested}
                                onChange={(ev) => setForm({ ...form, days_requested: ev.target.value })}
                            />
                        </div>

                        <div>
                            <label className="block text-sm">Reason (optional)</label>
                            <textarea
                                className="mt-1 w-full border rounded px-2 py-1"
                                rows={3}
                                value={form.reason}
                                onChange={(ev) => setForm({ ...form, reason: ev.target.value })}
                            />
                        </div>

                        <div className="flex items-center gap-2">
                            <button type="submit" className="rounded bg-blue-600 text-white px-3 py-1 text-sm">
                                Request Leave
                            </button>
                            <button
                                type="button"
                                className="rounded border px-3 py-1 text-sm"
                                onClick={() => setForm({ leave_type_id: "", start_date: "", end_date: "", days_requested: 1, reason: "" })}
                            >
                                Reset
                            </button>
                        </div>
                    </form>
                </div>
            </div>

            <div>
                <h2 className="text-xl font-semibold mb-2">Policies & Holidays</h2>
                <div className="grid md:grid-cols-2 gap-4">
                    <div className="rounded border p-3">
                        <div className="font-medium mb-1">Policies</div>
                        {policies.length === 0 ? (
                            <div className="text-slate-600 text-sm">None</div>
                        ) : (
                            <div>
                                <div className="mb-2 flex items-center gap-2">
                                    <label className="text-sm">Filter by leave type</label>
                                    <select
                                        className="border rounded px-2 py-1 text-sm"
                                        value={policyFilterType}
                                        onChange={(e) => setPolicyFilterType(e.target.value)}
                                    >
                                        <option value="">All types</option>
                                        {types.map((t) => (
                                            <option key={t.leave_type_id || t.id} value={String(t.leave_type_id || t.id)}>
                                                {t.name || t.leave_type_name || `Type ${t.leave_type_id || t.id}`}
                                            </option>
                                        ))}
                                    </select>
                                </div>

                                {/* Group policies by leave_type (respecting filter) */}
                                {(() => {
                                    const filtered = policyFilterType
                                        ? policies.filter((p) => String(p.leave_type_id) === String(policyFilterType))
                                        : policies;
                                    const groups = groupBy(filtered, (p) => p.leave_type_id + "::" + (p.leave_type_name || p.type || p.leave_type_id));
                                    return Object.entries(groups).map(([groupKey, items]) => {
                                        const [, label] = groupKey.split("::");
                                        return (
                                            <div key={groupKey} className="mb-3">
                                                <div className="text-sm font-medium mb-1">{label}</div>
                                                <div className="overflow-x-auto">
                                                    <table className="w-full text-sm table-auto">
                                                        <thead>
                                                            <tr className="text-left text-xs text-slate-600">
                                                                <th className="pb-1 pr-2">Policy</th>
                                                                <th className="pb-1 pr-2">Accrual</th>
                                                                <th className="pb-1 pr-2">Effective</th>
                                                                <th className="pb-1 pr-2">Max</th>
                                                                <th className="pb-1 pr-2">Waiting</th>
                                                            </tr>
                                                        </thead>
                                                        <tbody>
                                                            {items.map((p) => (
                                                                <tr key={p.leave_policy_id || p.policy_id || p.id} className="border-t">
                                                                    <td className="py-2 pr-2">{p.name || `Policy ${p.leave_policy_id || p.policy_id || p.id}`}</td>
                                                                    <td className="py-2 pr-2">{p.accrual_unit || "-"} ({p.accrual_amount ?? "0"})</td>
                                                                    <td className="py-2 pr-2">{fmtDate(p.effective_from)}{p.effective_to ? ` → ${fmtDate(p.effective_to)}` : ""}</td>
                                                                    <td className="py-2 pr-2">{p.max_balance ?? "—"}</td>
                                                                    <td className="py-2 pr-2">{p.waiting_period_days ?? 0}d</td>
                                                                </tr>
                                                            ))}
                                                        </tbody>
                                                    </table>
                                                </div>
                                            </div>
                                        );
                                    });
                                })()}
                            </div>
                        )}
                    </div>
                    <div className="rounded border p-3">
                        <div className="font-medium mb-1">Holidays</div>
                        {holidays.length === 0 ? (
                            <div className="text-slate-600 text-sm">None</div>
                        ) : (
                            <div className="space-y-3">
                                {Object.entries(groupBy(holidays, (h) => fmtMonth(h.date))).map(([month, items]) => (
                                    <div key={month}>
                                        <div className="text-sm font-medium mb-1">{month}</div>
                                        <ul className="text-sm space-y-1">
                                            {items.map((h) => (
                                                <li key={h.holiday_id || h.id} className="p-2 rounded flex items-center justify-between hover:bg-slate-50">
                                                    <div>
                                                        <div className="font-medium">{h.name}</div>
                                                        <div className="text-xs text-slate-600">{fmtDate(h.date)}</div>
                                                    </div>
                                                    {h.is_company_wide ? (
                                                        <div className="text-xs bg-green-100 text-green-800 px-2 py-0.5 rounded">Company-wide</div>
                                                    ) : null}
                                                </li>
                                            ))}
                                        </ul>
                                    </div>
                                ))}
                            </div>
                        )}
                    </div>
                </div>
            </div>
        </section>
    );
}
