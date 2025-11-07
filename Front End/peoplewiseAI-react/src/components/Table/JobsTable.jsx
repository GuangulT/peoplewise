import React from "react";
import DataTable from "./DataTable";

export default function JobsTable({ rows = [], loading = false, onRowClick }) {
  const columns = [{ header:"Job Title", accessorKey:"title" },{ header:"Dept", accessorKey:"department" },{ header:"Openings", accessorKey:"openings" }];
  return <DataTable columns={columns} data={rows} loading={loading} onRowClick={onRowClick} />;
}
