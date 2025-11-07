import React from "react";
import { NavLink } from "react-router-dom";

/**
 * Shared section header used across layouts.
 * Props:
 * - title: string
 * - subtitle: string (optional)
 * - icon: React node (optional)
 * - tabs: [{ to, label }] (optional)
 * - right: React node (optional) - actions on the right
 */
export default function SectionHeader({ title, subtitle, icon = null, tabs = [], right = null }) {
  const Tab = ({ to, label }) => (
    <NavLink
      to={to}
      className={({ isActive }) =>
        `px-3 py-2 rounded-xl text-sm font-medium transition-colors ${isActive ? "bg-primary/10 text-primary" : "text-onSurface/80 hover:text-primary"}`
      }
      end
    >
      {label}
    </NavLink>
  );

  return (
    <div className="sticky top-0 z-30 border-b bg-surface/95 px-6 py-4 backdrop-blur">
      <div className="mx-auto max-w-7xl">
        <div className="flex items-center gap-6">
          {icon && <div className="text-primary">{icon}</div>}
          <div>
            <div className="text-2xl font-semibold leading-6 text-onSurface">{title}</div>
            {subtitle && <div className="text-onSurface/70 mt-1">{subtitle}</div>}
          </div>

          <nav className="ml-auto flex flex-wrap gap-2">{tabs.map((t) => <Tab key={t.to} to={t.to} label={t.label} />)}</nav>

          {right && <div className="ml-4">{right}</div>}
        </div>
      </div>
    </div>
  );
}
