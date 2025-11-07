// src/layout/PersonnelLayout.jsx
import React from "react";
import { NavLink, Outlet, useLocation } from "react-router-dom";
import SectionHeader from "./SectionHeader";

const tabs = [
  { to: "/personnel/directory", label: "Directory" },
  { to: "/personnel/departments", label: "Departments" },
  { to: "/personnel/org-chart", label: "Org Chart" },

];

export default function PersonnelLayout() {
  const { pathname } = useLocation();

  const linkClass = ({ isActive }) =>
    [
      "rounded-md px-3 py-2 text-sm font-medium transition-colors",
      isActive
        ? "bg-primary/10 text-primary"
        : "text-onSurface/80 hover:text-primary",
    ].join(" ");

  return (
    <section className="flex min-h-full flex-col">
      <SectionHeader title="Personnel" subtitle="HR directory, departments, and organization chart" tabs={tabs} />

      {/* Body */}
      <div className="mx-auto w-full max-w-7xl flex-1 p-4">
        <Outlet />
      </div>
    </section>
  );
}
