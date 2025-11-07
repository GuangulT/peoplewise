// src/layout/HiringLayout.jsx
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

export default function HiringLayout() {
    const location = useLocation();
    const navigate = useNavigate();

    React.useEffect(() => {
        if (location.pathname === "/hiring") {
            navigate("/hiring/jobs", { replace: true });
        }
    }, [location.pathname, navigate]);

    return (
        <div className="min-h-screen bg-slate-50">
            <SectionHeader
                title="Hiring"
                subtitle="Jobs · Candidates · Ranking · Resume Screen"
                tabs={[
                    { to: "/hiring/jobs", label: "Jobs" },
                    { to: "/hiring/candidates", label: "Candidates" },
                    { to: "/hiring/ranking", label: "Ranking (AI)" },
                    { to: "/hiring/resume-screen", label: "Resume Screen" },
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
