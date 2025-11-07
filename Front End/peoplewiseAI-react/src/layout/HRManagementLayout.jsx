// src/layout/HRManagementLayout.jsx
import React from "react";
import { NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";
import SectionHeader from "./SectionHeader";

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

export default function HRManagementLayout() {
    const location = useLocation();
    const navigate = useNavigate();

    // If someone hits a leaf parent like /hr/assets exactly, show its index child
    React.useEffect(() => {
        if (location.pathname === "/hr") {
            navigate("/hr/assets", { replace: true });
        }
    }, [location.pathname, navigate]);

    return (
        <div className="min-h-screen bg-slate-50">
            <SectionHeader
                title="HR Management"
                subtitle="Assets · HR Cases · Leave"
                tabs={[
                    { to: "/hr/assets", label: "Assets" },
                    { to: "/hr/hr-cases", label: "HR Cases" },
                    { to: "/hr/leave", label: "Leave" },
                ]}
            />

            {/* Content */}
            <div className="mx-auto max-w-7xl px-6 py-6">
                <div className="rounded-2xl border bg-white shadow-sm">
                    <div className="p-6">
                        <Outlet />
                    </div>
                </div>
            </div>
        </div>
    );
}
