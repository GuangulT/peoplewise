import React from "react";
import DataTable from "./DataTable";

export default function CertificationsTable({ rows = [], loading = false, onRowClick }) {
  const columns = [{ header:"Name", accessorKey:"name" },{ header:"Issuer", accessorKey:"issuer" },{ header:"Expires", accessorKey:"expires_on" }];
  return <DataTable columns={columns} data={rows} loading={loading} onRowClick={onRowClick} />;
}
