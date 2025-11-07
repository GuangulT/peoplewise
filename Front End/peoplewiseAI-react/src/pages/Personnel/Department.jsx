// src/pages/Personnel/Department.jsx
import React, { useEffect, useMemo, useState } from "react";
import { useQuery, useMutation, useQueryClient } from "@tanstack/react-query";
import {
  listDepartments,
  createDepartment,
  updateDepartment,
  deleteDepartment,
} from "../../query/departments.js";
import DepartmentsTable from "../../components/Table/departmentsTable.jsx";
import useConfirm from "../../components/Feedback/useConfirm.js";
import InlineError from "../../components/Feedback/InlineError.jsx";

function DeptFormModal({ open, initial, onClose, onSave, busy, error }) {
  const [form, setForm] = useState({ dept_name: "", parent_dept_id: "", location_id: "" });

  useEffect(() => {
    if (initial) {
      setForm({
        dept_name: initial.dept_name ?? "",
        parent_dept_id: initial.parent_dept_id ?? "",
        location_id: initial.location_id ?? "",
      });
    } else {
      setForm({ dept_name: "", parent_dept_id: "", location_id: "" });
    }
  }, [initial]);

  if (!open) return null;

  function handleSubmit(e) {
    e.preventDefault();
    const payload = {
      dept_name: form.dept_name,
      parent_dept_id: form.parent_dept_id === "" ? null : Number(form.parent_dept_id),
      location_id: form.location_id === "" ? null : Number(form.location_id),
    };
    onSave(payload);
  }

  return (
    <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
      <form onSubmit={handleSubmit} className="w-full max-w-md rounded-lg bg-surface p-5 shadow-xl">
        <h3 className="mb-3 text-lg font-semibold">
          {initial ? "Edit Department" : "Add Department"}
        </h3>

        <div className="space-y-3">
          <label className="flex flex-col text-sm">
            Name
            <input
              className="rounded border px-3 py-2"
              required
              value={form.dept_name}
              onChange={e => setForm(f => ({ ...f, dept_name: e.target.value }))}
            />
          </label>
          <label className="flex flex-col text-sm">
            Parent Department ID (optional)
            <input
              className="rounded border px-3 py-2"
              type="number"
              placeholder="e.g. 2"
              value={form.parent_dept_id}
              onChange={e => setForm(f => ({ ...f, parent_dept_id: e.target.value }))}
            />
          </label>
          <label className="flex flex-col text-sm">
            Location ID (optional)
            <input
              className="rounded border px-3 py-2"
              type="number"
              placeholder="e.g. 1"
              value={form.location_id}
              onChange={e => setForm(f => ({ ...f, location_id: e.target.value }))}
            />
          </label>

          <InlineError error={error} />
        </div>

        <div className="mt-4 flex justify-end gap-2">
          <button type="button" onClick={onClose} className="rounded px-4 py-2 text-sm">
            Cancel
          </button>
          <button
            type="submit"
            disabled={busy}
            className="btn btn-primary px-4 py-2 text-sm"
          >
            {busy ? "Saving…" : initial ? "Update" : "Create"}
          </button>
        </div>
      </form>
    </div>
  );
}

export default function Department() {
  const qc = useQueryClient();
  const { confirm, Confirm } = useConfirm();

  const [page, setPage] = useState(1);
  const [modal, setModal] = useState({ open: false, initial: null });

  const { data, isLoading, isError, error, isFetching } = useQuery({
    queryKey: ["departments", page],
    queryFn: () => listDepartments({ page, limit: 20, sort: "name:asc,created_at:desc" }),
    keepPreviousData: true,
    staleTime: 5 * 60 * 1000,
  });

  const rows = useMemo(
    () => data?.items ?? data?.data?.items ?? data ?? [],
    [data]
  );
  const pagination = data?.pagination ?? data?.data?.pagination ?? null;
  const totalPages = pagination?.total_pages ?? 1;

  const invalidate = () => qc.invalidateQueries({ queryKey: ["departments"], exact: false });

  const createMut = useMutation({ mutationFn: createDepartment, onSuccess: invalidate });
  const updateMut = useMutation({
    mutationFn: ({ id, values }) => updateDepartment(id, values),
    onSuccess: invalidate,
  });
  const deleteMut = useMutation({ mutationFn: deleteDepartment, onSuccess: invalidate });

  async function handleSave(values) {
    try {
      if (modal.initial?.department_id ?? modal.initial?.id) {
        const id = modal.initial.department_id ?? modal.initial.id;
        await updateMut.mutateAsync({ id, values });
      } else {
        await createMut.mutateAsync(values);
        setPage(1);
      }
      setModal({ open: false, initial: null });
    } catch {
      // form will show error
    }
  }

  async function handleDelete(id) {
    const ok = await confirm({
      title: "Delete department?",
      message:
        "Deleting a department may impact child departments and employees. Are you sure?",
      confirmText: "Delete",
      cancelText: "Cancel",
      danger: true,
    });
    if (!ok) return;
    try {
      await deleteMut.mutateAsync(id);
    } catch {
      // InlineError below will show it
    }
  }

  return (
    <section className="space-y-4">
      <Confirm />

      <header className="flex items-center justify-between">
        <h2 className="text-xl font-semibold">Departments</h2>
        <button
          className="btn btn-primary"
          onClick={() => setModal({ open: true, initial: null })}
        >
          Add Department
        </button>
      </header>

      <InlineError error={error} />
      <InlineError error={deleteMut.error} />

      {isLoading ? (
        <p>Loading…</p>
      ) : rows.length === 0 ? (
        <div className="rounded border p-4 text-sm text-onSurface/70">
          No departments found.
        </div>
      ) : (
        <>
          <DepartmentsTable
            data={rows}
            onEdit={row => setModal({ open: true, initial: row })}
            onDelete={id => handleDelete(id)}
            onViewEmployees={id => {
              // optional: navigate to a filtered Directory by dept
              // navigate(`/personnel/directory?department_id=${id}`);
              console.log("View employees of dept", id);
            }}
          />
          {pagination && (
            <div className="mt-3 flex items-center justify-center gap-4">
              <button
                className="btn btn-outline"
                disabled={!pagination.has_prev}
                onClick={() => pagination.has_prev && setPage(p => Math.max(1, p - 1))}
              >
                Prev
              </button>
              <span className="text-sm">
                Page {pagination.page ?? page} / {totalPages} {isFetching && "…"}
              </span>
              <button
                className="btn btn-outline"
                disabled={!pagination.has_next}
                onClick={() =>
                  pagination.has_next &&
                  setPage(p => Math.min(totalPages, p + 1))
                }
              >
                Next
              </button>
            </div>
          )}
        </>
      )}

      <DeptFormModal
        open={modal.open}
        initial={modal.initial}
        onClose={() => setModal({ open: false, initial: null })}
        onSave={handleSave}
        busy={createMut.isPending || updateMut.isPending}
        error={createMut.error || updateMut.error}
      />
    </section>
  );
}
