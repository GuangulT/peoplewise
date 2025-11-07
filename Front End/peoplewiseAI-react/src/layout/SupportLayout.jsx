import React from "react";
import SectionHeader from "./SectionHeader";

export default function SupportLayout({ title = "Support", actions = null, children }) {
  const tabs = [
    { to: "/support/hr-cases", label: "HR Cases" },
    { to: "/support/certifications", label: "Certifications" },
    { to: "/support/work-authorizations", label: "Work Authorizations" },
  ];

  return (
    <div className="p-6">
      <SectionHeader title={title} tabs={tabs} right={actions} />

      <div className="mt-4">{children}</div>
    </div>
  );
}
