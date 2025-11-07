import React from "react";
import DataTable from "./DataTable";

export default function CandidatesTable({ rows = [], loading = false, onRowClick }) {
  const columns = [{ header:"Name", accessorKey:"name" },{ header:"Email", accessorKey:"email" },{ header:"Score", accessorKey:"ai_score" }];
  return <DataTable columns={columns} data={rows} loading={loading} onRowClick={onRowClick} />;
}
