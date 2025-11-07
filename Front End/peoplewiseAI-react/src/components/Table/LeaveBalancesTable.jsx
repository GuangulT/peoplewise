import React from "react";
import DataTable from "./DataTable";

export default function LeaveBalancesTable({ rows = [], loading = false, onRowClick }) {
  const columns = [{ header:"Leave Type", accessorKey:"leave_type" },{ header:"Balance (days)", accessorKey:"balance_days" },{ header:"YTD Taken", accessorKey:"ytd_taken" }];
  return <DataTable columns={columns} data={rows} loading={loading} onRowClick={onRowClick} />;
}
