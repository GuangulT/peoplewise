// src/components/Table/orgChartTable.jsx
import React, { useMemo } from "react";
import { useReactTable, getCoreRowModel, flexRender } from "@tanstack/react-table";
import { Users, Eye } from "lucide-react";

/**
 * Props:
 *  - data: array of root hierarchy nodes (API shape from /departments/hierarchy)
 *  - onViewEmployees?(department_id)
 *  - onSelectDepartment?(department_id)
 */
export default function OrgChartTable({ data, onViewEmployees, onSelectDepartment }) {
  // flatten hierarchy for a simple table while keeping an indent level
  const rows = useMemo(() => {
    const out = [];
    function walk(node, depth = 0) {
      out.push({ ...node, __depth: depth });
      if (Array.isArray(node.children)) {
        node.children.forEach((child) => {
          // child may be a short object ({department_id, dept_name}), normalize minimal fields
          const normalized =
            child.dept_name || child.department_id
              ? { ...child, dept_name: child.dept_name ?? "(unnamed)", children: child.children ?? [] }
              : child;
          walk(normalized, depth + 1);
        });
      }
    }
    const arr = Array.isArray(data) ? data : data ? [data] : [];
    arr.forEach((n) => walk(n, 0));
    return out;
  }, [data]);

  const columns = useMemo(
    () => [
      {
        header: "ID",
        accessorKey: "department_id",
        size: 80,
      },
      {
        header: "Name",
        id: "name",
        cell: ({ row }) => {
          const d = row.original;
          const indent = d.__depth ? d.__depth * 16 : 0;
          return (
            <div className="flex items-center">
              <div style={{ width: indent }} />
              <button
                className="text-left font-medium hover:underline"
                onClick={() => onSelectDepartment?.(d.department_id ?? d.id)}
                title="Select Department"
              >
                {d.dept_name ?? "—"}
              </button>
            </div>
          );
        },
      },
      {
        header: "Parent",
        cell: ({ row }) => row.original?.parent?.dept_name ?? "—",
      },
      {
        header: "Employees",
        accessorKey: "employee_count",
        size: 100,
        cell: ({ getValue }) => {
          const v = getValue();
          return typeof v === "number" ? v : "—";
        },
      },
      {
        header: "Location",
        id: "location",
        cell: ({ row }) => {
          const loc = row.original?.location;
          if (!loc) return "—";
          const city = loc.city ?? "";
          const country = loc.country ?? "";
          return [city, country].filter(Boolean).join(", ") || "—";
        },
      },
      {
        header: "Actions",
        id: "actions",
        size: 120,
        cell: ({ row }) => {
          const d = row.original;
          const deptId = d.department_id ?? d.id;
          return (
            <div className="flex gap-2">
              <button
                className="rounded p-1 hover:bg-black/5"
                title="View Employees"
                onClick={() => onViewEmployees?.(deptId)}
              >
                <Users size={16} />
              </button>
              <button
                className="rounded p-1 hover:bg-black/5"
                title="Select Department"
                onClick={() => onSelectDepartment?.(deptId)}
              >
                <Eye size={16} />
              </button>
            </div>
          );
        },
      },
    ],
    [onSelectDepartment, onViewEmployees]
  );

  const table = useReactTable({
    data: rows,
    columns,
    getCoreRowModel: getCoreRowModel(),
  });

  return (
    <div className="overflow-x-auto rounded-md border bg-white shadow">
      <table className="min-w-full border-collapse">
        <thead className="bg-zinc-50">
          {table.getHeaderGroups().map((hg) => (
            <tr key={hg.id}>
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
    </div>
  );
}
