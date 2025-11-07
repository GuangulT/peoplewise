import React from "react";
import DataTable from "./DataTable";

export default function HRCasesTable({ rows = [], loading = false, onRowClick }) {
  const columns = [{ header:"Case #", accessorKey:"case_id" },{ header:"Subject", accessorKey:"subject" },{ header:"Status", accessorKey:"status" },{ header:"Opened", accessorKey:"created_at" }];
  return <DataTable columns={columns} data={rows} loading={loading} onRowClick={onRowClick} />;
}
