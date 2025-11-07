// src/pages/Personnel/Directory.jsx
import { useEffect, useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
    getEmployees,
    searchEmployees,
    createEmployee,
    updateEmployee,
    deleteEmployee,
} from "../../query/employees.js";
import EmployeeTable from "../../components/Table/EmployeeTable.jsx";
import EmployeeForm from "../../components/Forms/EmployeeForm.jsx";
import InlineError from "../../components/Feedback/InlineError.jsx";
import EmptyState from "../../components/Feedback/EmptyState.jsx";
import useConfirm from "../../components/Feedback/useConfirm.js";

const PAGE_SIZE = 20;

// helpers to normalize various API shapes
const itemsFrom = (r) =>
    Array.isArray(r?.items) ? r.items
        : Array.isArray(r?.data?.items) ? r.data.items
            : Array.isArray(r) ? r
                : [];

const paginationFrom = (r) => r?.pagination ?? r?.data?.pagination ?? null;

const totalFrom = (r) =>
    Number(
        paginationFrom(r)?.total_items ??
        r?.total ??
        r?.count ??
        itemsFrom(r).length ??
        0
    );

const totalPagesFrom = (r, pageSize) =>
    Number(
        paginationFrom(r)?.total_pages ??
        Math.max(1, Math.ceil(totalFrom(r) / pageSize))
    );

const hasPrevFrom = (r, page) => {
    const p = paginationFrom(r);
    if (typeof p?.has_prev === "boolean") return p.has_prev;
    return page > 1;
};

const hasNextFrom = (r, page, pageSize) => {
    const p = paginationFrom(r);
    if (typeof p?.has_next === "boolean") return p.has_next;
    return page < totalPagesFrom(r, pageSize);
};

export default function Directory() {
    const qc = useQueryClient();
    const { confirm, Confirm } = useConfirm();

    // filters
    const [q, setQ] = useState("");
    const [dept, setDept] = useState("");
    const [status, setStatus] = useState(""); // active|on_leave|terminated
    const [page, setPage] = useState(1);
    const [modal, setModal] = useState({ open: false, initial: null });

    // debounced q so we don't fire on every keystroke
    const [qDebounced, setQDebounced] = useState(q);
    useEffect(() => {
        const id = setTimeout(() => setQDebounced(q.trim()), 300);
        return () => clearTimeout(id);
    }, [q]);

    // choose list vs search endpoint
    const useSearch = qDebounced.length >= 2;

    const { data: raw, isLoading, isFetching, isError, error } = useQuery({
        queryKey: ["employees", { page, limit: PAGE_SIZE, q: qDebounced, dept, status, useSearch }],
        queryFn: () =>
            useSearch
                ? searchEmployees({
                    q: qDebounced,
                    page,
                    limit: PAGE_SIZE,
                    department_id: dept || undefined,
                    status: status || undefined,
                })
                : getEmployees(page, PAGE_SIZE, "name:asc,created_at:desc", {
                    department_id: dept || undefined,
                    status: status || undefined,
                }),
        keepPreviousData: true,
        staleTime: 5 * 60 * 1000,
    });

    const employees = itemsFrom(raw);
    const totalPages = totalPagesFrom(raw, PAGE_SIZE);
    const hasPrev = hasPrevFrom(raw, page);
    const hasNext = hasNextFrom(raw, page, PAGE_SIZE);

    const invalidateAll = () =>
        qc.invalidateQueries({ queryKey: ["employees"], exact: false });

    const createMut = useMutation({ mutationFn: createEmployee, onSuccess: invalidateAll });

    const updateMut = useMutation({
        mutationFn: ({ id, values }) => updateEmployee(id, values),
        onSuccess: () => invalidateAll(),
    });

    const deleteMut = useMutation({
        mutationFn: deleteEmployee,
        onSuccess: () => invalidateAll(),
    });

    async function handleSave(values) {
        try {
            if (modal.initial?.id || modal.initial?.employee_id) {
                const eid = modal.initial.employee_id ?? modal.initial.id;
                await updateMut.mutateAsync({ id: eid, values });
            } else {
                await createMut.mutateAsync(values);
                setPage(1);
            }
            setModal({ open: false, initial: null });
        } catch {
            // keep dialog open; form shows error if any
        }
    }

    async function handleDelete(id) {
        const ok = await confirm({
            title: "Delete employee?",
            message:
                "This will permanently delete the employee record. This action cannot be undone.",
            confirmText: "Delete",
            cancelText: "Cancel",
            danger: true,
        });
        if (!ok) return;
        try {
            await deleteMut.mutateAsync(id);
        } catch {
            // error is surfaced below with InlineError
        }
    }

    // reset to page 1 whenever filters change (except page)
    useEffect(() => {
        setPage(1);
    }, [qDebounced, dept, status]);

    return (
        <section className="p-6 space-y-4">
            {/* Confirm dialog host */}
            <Confirm />

            <header className="flex flex-col gap-3 sm:flex-row sm:items-end sm:justify-between">
                <div className="space-y-2">
                    <h1 className="text-2xl font-semibold">Employees</h1>
                    <div className="flex flex-wrap gap-2">
                        <input
                            className="rounded border px-3 py-2"
                            placeholder="Search by name, email…"
                            value={q}
                            onChange={(e) => setQ(e.target.value)}
                        />
                        <select
                            className="rounded border px-3 py-2"
                            value={dept}
                            onChange={(e) => setDept(e.target.value)}
                        >
                            <option value="">All Departments</option>
                            {/* replace with real dept list later */}
                            <option value="1">Engineering</option>
                            <option value="2">HR</option>
                            <option value="3">Finance</option>
                        </select>
                        <select
                            className="rounded border px-3 py-2"
                            value={status}
                            onChange={(e) => setStatus(e.target.value)}
                        >
                            <option value="">All Status</option>
                            <option value="active">Active</option>
                            <option value="on_leave">On Leave</option>
                            <option value="terminated">Terminated</option>
                        </select>
                    </div>
                </div>

                <button
                    onClick={() => setModal({ open: true, initial: null })}
                    className="btn btn-primary self-start"
                >
                    Add employee
                </button>
            </header>

            <InlineError error={error} />

            {isLoading ? (
                <p>Loading…</p>
            ) : employees.length === 0 ? (
                <EmptyState
                    title="No employees found"
                    description={
                        qDebounced
                            ? `No results for “${qDebounced}”. Try broadening your search.`
                            : "Get started by adding your first employee."
                    }
                    action={
                        <button
                            onClick={() => setModal({ open: true, initial: null })}
                            className="btn btn-primary mt-2"
                        >
                            Add employee
                        </button>
                    }
                />
            ) : (
                <>
                    <EmployeeTable
                        data={employees}
                        onEdit={(emp) => setModal({ open: true, initial: emp })}
                        onDelete={(id) => handleDelete(id)}
                    />

                    <InlineError error={deleteMut.error} />

                    <div className="mt-3 flex items-center justify-center gap-4">
                        <button
                            className="btn btn-outline"
                            disabled={!hasPrev}
                            onClick={() => hasPrev && setPage((p) => p - 1)}
                        >
                            Prev
                        </button>
                        <span className="text-sm">
                            Page {page} / {totalPages} {isFetching && "…"}
                        </span>
                        <button
                            className="btn btn-outline"
                            disabled={!hasNext}
                            onClick={() => hasNext && setPage((p) => p + 1)}
                        >
                            Next
                        </button>
                    </div>
                </>
            )}

            <EmployeeForm
                open={modal.open}
                initial={modal.initial}
                onClose={() => setModal({ open: false, initial: null })}
                onSave={handleSave}
                saving={createMut.isPending || updateMut.isPending}
                error={createMut.error || updateMut.error}
            />
        </section>
    );
}
