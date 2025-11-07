// src/components/Forms/EmployeeForm.jsx
import { useState, useEffect } from "react";

const EMPTY = {
    first_name: "",
    last_name: "",
    email: "",
    phone: "",
    date_of_birth: "",
    hire_date: "",
    current_salary: 0,
    department_id: "",
    job_id: "",
    manager_id: "",
    ssn: "",
};

export default function EmployeeForm({ open, onClose, onSave, initial, saving, error }) {
    const [form, setForm] = useState(EMPTY);

    useEffect(() => {
        if (!open) return;               // avoid flicker on close
        if (initial) {
            setForm({
                ...EMPTY,
                ...initial,
                // Normalize nested → IDs (note manager.id)
                department_id: initial.department_id ?? initial.department?.department_id ?? "",
                job_id: initial.job_id ?? initial.job?.job_id ?? "",
                manager_id: initial.manager_id ?? initial.manager?.id ?? "",
                // Date inputs expect YYYY-MM-DD
                date_of_birth: (initial.date_of_birth || "").slice(0, 10),
                hire_date: (initial.hire_date || "").slice(0, 10),
                current_salary: initial.current_salary ?? 0,
            });
        } else {
            setForm(EMPTY);
        }
    }, [initial, open]);

    if (!open) return null;

    function handleSubmit(e) {
        e.preventDefault();
        const toNum = (v) => (v === "" ? undefined : Number(v));
        onSave({
            ...form,
            current_salary: toNum(form.current_salary),
            department_id: toNum(form.department_id),
            job_id: toNum(form.job_id),
            manager_id: toNum(form.manager_id),
        });
    }

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/35 p-3">
            <form onSubmit={handleSubmit} className="w-full max-w-3xl space-y-4 rounded bg-surface p-6 shadow-md">
                <h2 className="text-lg font-semibold">{initial ? "Edit Employee" : "Add Employee"}</h2>

                <div className="grid gap-4 sm:grid-cols-2">
                    {/* left column */}
                    <label className="flex flex-col gap-1">
                        <span>First Name</span>
                        <input required value={form.first_name}
                            onChange={(e) => setForm({ ...form, first_name: e.target.value })}
                            className="rounded border p-2" />
                    </label>

                    <label className="flex flex-col gap-1">
                        <span>Last Name</span>
                        <input required value={form.last_name}
                            onChange={(e) => setForm({ ...form, last_name: e.target.value })}
                            className="rounded border p-2" />
                    </label>

                    <label className="flex flex-col gap-1">
                        <span>Email</span>
                        <input type="email" required value={form.email}
                            onChange={(e) => setForm({ ...form, email: e.target.value })}
                            className="rounded border p-2" />
                    </label>

                    <label className="flex flex-col gap-1">
                        <span>Phone</span>
                        <input value={form.phone}
                            onChange={(e) => setForm({ ...form, phone: e.target.value })}
                            className="rounded border p-2" />
                    </label>

                    <label className="flex flex-col gap-1">
                        <span>Date of birth</span>
                        <input type="date" required value={form.date_of_birth}
                            onChange={(e) => setForm({ ...form, date_of_birth: e.target.value })}
                            className="rounded border p-2" />
                    </label>

                    <label className="flex flex-col gap-1">
                        <span>Hire Date</span>
                        <input type="date" required value={form.hire_date}
                            onChange={(e) => setForm({ ...form, hire_date: e.target.value })}
                            className="rounded border p-2" />
                    </label>

                    {/* right column */}
                    <label className="flex flex-col gap-1">
                        <span>Salary</span>
                        <input type="number" min="0" step="0.01" required
                            value={form.current_salary}
                            onChange={(e) => setForm({ ...form, current_salary: e.target.value })}
                            className="rounded border p-2" />
                    </label>

                    <label className="flex flex-col gap-1">
                        <span>SSN</span>
                        <input required value={form.ssn}
                            onChange={(e) => setForm({ ...form, ssn: e.target.value })}
                            className="rounded border p-2" />
                    </label>

                    <label className="flex flex-col gap-1">
                        <span>Department ID</span>
                        <input type="number" min="1" value={form.department_id}
                            onChange={(e) => setForm({ ...form, department_id: e.target.value })}
                            className="rounded border p-2" />
                    </label>

                    <label className="flex flex-col gap-1">
                        <span>Job ID</span>
                        <input type="number" min="1" value={form.job_id}
                            onChange={(e) => setForm({ ...form, job_id: e.target.value })}
                            className="rounded border p-2" />
                    </label>

                    <label className="flex flex-col gap-1">
                        <span>Manager ID</span>
                        <input type="number" min="1" value={form.manager_id}
                            onChange={(e) => setForm({ ...form, manager_id: e.target.value })}
                            className="rounded border p-2" />
                    </label>
                </div>

                {error && (
                    <div className="rounded border border-red-300 bg-red-50 p-2 text-sm text-red-700">
                        {String(error?.message || error)}
                    </div>
                )}

                <div className="mt-4 flex justify-end gap-2">
                    <button type="button" onClick={onClose} className="rounded px-4 py-2">Cancel</button>
                    <button type="submit" disabled={!!saving} className="btn btn-primary">
                        {saving ? "Saving…" : initial ? "Update" : "Create"}
                    </button>
                </div>
            </form>
        </div>
    );
}
