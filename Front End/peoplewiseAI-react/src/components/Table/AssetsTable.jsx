import React from "react";
import DataTable from "./DataTable";

export default function AssetsTable({ rows = [], loading = false, onRowClick }) {
  const columns = [{ header:"Asset Tag", accessorKey:"asset_tag" },{ header:"Type", accessorKey:"type" },{ header:"Model", accessorKey:"model" },{ header:"Status", accessorKey:"status" }];
  return <DataTable columns={columns} data={rows} loading={loading} onRowClick={onRowClick} />;
}
