import React from "react";
import DataTable from "./DataTable";

export default function LeaveRequestsTable({ rows = [], loading = false, onRowClick }) {
  const columns = [{ header:"Employee", accessorKey:"employee_name" },{ header:"Type", accessorKey:"leave_type" },{ header:"Dates", accessorKey:"date_range" },{ header:"Status", accessorKey:"status" }];
  return <DataTable columns={columns} data={rows} loading={loading} onRowClick={onRowClick} />;
}
