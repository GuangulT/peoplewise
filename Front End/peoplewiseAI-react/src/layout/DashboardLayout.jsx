import React from "react";
import PageHeader from "./PageHeader";

export default function DashboardLayout({ title = "Dashboard", actions = null, children }) {
  return (
    <div className="p-6">
      <PageHeader title={title} actions={actions} />
      <div className="mt-4">{children}</div>
    </div>
  );
}
