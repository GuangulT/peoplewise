// src/components/Table/departmentsTable.jsx
import React, { useMemo } from "react";
import { useReactTable, getCoreRowModel, flexRender } from "@tanstack/react-table";
import { Pencil, Trash2, Users } from "lucide-react";

/**
 * Props:
 * - data: array of department rows (API shape)
 * - onEdit(row)
 * - onDelete(department_id)
 * - onViewEmployees?(department_id)
 */
export default function DepartmentsTable({ data, onEdit, onDelete, onViewEmployees }) {
    const columns = useMemo(
        () => [
            { header: "ID", accessorKey: "department_id" },
            { header: "Name", accessorKey: "dept_name" },
            {
                header: "Parent",
                cell: ({ row }) => row.original?.parent?.dept_name ?? "—",
            },
            {
                header: "Location",
                cell: ({ row }) => {
                    const loc = row.original?.location;
                    if (!loc) return "—";
                    const city = loc.city ?? "";
                    const country = loc.country ?? "";
                    return [city, country].filter(Boolean).join(", ") || "—";
                },
            },
            {
                header: "Employees",
                accessorKey: "employee_count",
            },
            {
                header: "Actions",
                id: "actions",
                cell: ({ row }) => {
                    const d = row.original;
                    const deptId = d.department_id ?? d.id;
                    return (
                        <div className="flex gap-2">
                            <button
                                title="Edit"
                                onClick={() => onEdit?.(d)}
                                className="rounded p-1 hover:bg-black/5"
                            >
                                <Pencil size={16} />
                            </button>
                            <button
                                title="Delete"
                                onClick={() => onDelete?.(deptId)}
                                className="rounded p-1 hover:bg-black/5"
                            >
                                <Trash2 size={16} />
                            </button>
                            {onViewEmployees && (
                                <button
                                    title="View Employees"
                                    onClick={() => onViewEmployees(deptId)}
                                    className="rounded p-1 hover:bg-black/5"
                                >
                                    <Users size={16} />
                                </button>
                            )}
                        </div>
                    );
                },
            },
        ],
        [onEdit, onDelete, onViewEmployees]
    );

    const table = useReactTable({
        data: Array.isArray(data) ? data : [],
        columns,
        getCoreRowModel: getCoreRowModel(),
    });

    return (
        <table className="min-w-full border-collapse overflow-hidden rounded-md shadow">
            <thead>
                {table.getHeaderGroups().map((hg) => (
                    <tr key={hg.id} className="bg-zinc-50">
                        {hg.headers.map((h) => (
                            <th key={h.id} className="border-b px-3 py-2 text-left text-sm font-semibold">
                                {flexRender(h.column.columnDef.header, h.getContext())}
                            </th>
                        ))}
                    </tr>
                ))}
            </thead>
            <tbody>
                {table.getRowModel().rows.map((r) => (
                    <tr key={r.id} className="odd:bg-white even:bg-zinc-50 hover:bg-zinc-100">
                        {r.getVisibleCells().map((c) => (
                            <td key={c.id} className="border-b px-3 py-2 text-sm">
                                {flexRender(c.column.columnDef.cell ?? ((ctx) => ctx.getValue()), c.getContext())}
                            </td>
                        ))}
                    </tr>
                ))}
            </tbody>
        </table>
    );
}
