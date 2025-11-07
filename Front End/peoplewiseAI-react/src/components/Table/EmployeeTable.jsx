// src/components/Table/EmployeeTable.jsx
import { useMemo } from "react";
import { Link } from "react-router-dom";
import { useReactTable, getCoreRowModel, flexRender } from "@tanstack/react-table";

export default function EmployeeTable({ data, onEdit, onDelete }) {
    // Normalize id for table rows (prefer employee_id if present)
    const rows = useMemo(
        () =>
            (data || []).map((e) => ({
                ...e,
                __id: e.employee_id ?? e.id, // internal id for actions
            })),
        [data]
    );

    const columns = useMemo(
        () => [
            { header: "ID", accessorFn: (row) => row.employee_id ?? row.id, id: "id" },
            {
                header: "First Name",
                id: "first_name",
                accessorFn: (row) => row.first_name,
                cell: ({ row }) => {
                    const orig = row.original;
                    const id = orig.employee_id ?? orig.id ?? orig.__id;
                    return (
                        <Link to={`/personnel/profile/${id}`} className="text-primary hover:underline">
                            {orig.first_name}
                        </Link>
                    );
                },
            },
            { header: "Last Name", accessorKey: "last_name" },
            { header: "Email", accessorKey: "email" },
            { header: "Dept", accessorFn: (row) => row.department?.dept_name ?? "" },
            { header: "Job", accessorFn: (row) => row.job?.job_title ?? "" },
            {
                header: "Manager",
                accessorFn: (row) =>
                    row.manager
                        ? `${row.manager.first_name ?? ""} ${row.manager.last_name ?? ""}`.trim()
                        : "",
            },
            { header: "Hire Date", accessorFn: (row) => (row.hire_date || "").slice(0, 10) },
        ],
        [onEdit, onDelete]
    );

    const table = useReactTable({
        data: rows,
        columns,
        getCoreRowModel: getCoreRowModel(),
    });

    return (
        <div className="overflow-x-auto">
            <table className="w-full table-fixed border-collapse shadow-sm">
            <thead>
                {table.getHeaderGroups().map((hg) => (
                    <tr key={hg.id}>
                        {hg.headers.map((h) => (
                            <th key={h.id} className="border-b px-3 py-2 text-left whitespace-nowrap">
                                {h.column.columnDef.header}
                            </th>
                        ))}
                    </tr>
                ))}
            </thead>
            <tbody>
                {table.getRowModel().rows.map((r) => (
                    <tr key={r.id} className="odd:bg-zinc-100 even:bg-zinc-200 hover:bg-gray-200">
                        {r.getVisibleCells().map((c) => (
                            <td key={c.id} className="border-b px-3 py-2 align-top">
                                <div className="truncate max-w-[18rem]">{flexRender(c.column.columnDef.cell ?? c.column.columnDef.header, c.getContext())}</div>
                            </td>
                        ))}
                    </tr>
                ))}
            </tbody>
            </table>
        </div>
    );
}
