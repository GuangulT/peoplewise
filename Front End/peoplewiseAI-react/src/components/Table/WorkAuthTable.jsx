import React from "react";
import DataTable from "./DataTable";

export default function WorkAuthTable({ rows = [], loading = false, onRowClick }) {
  const columns = [{ header:"Doc Type", accessorKey:"doc_type" },{ header:"Country", accessorKey:"country" },{ header:"Expires", accessorKey:"expires_on" }];
  return <DataTable columns={columns} data={rows} loading={loading} onRowClick={onRowClick} />;
}
