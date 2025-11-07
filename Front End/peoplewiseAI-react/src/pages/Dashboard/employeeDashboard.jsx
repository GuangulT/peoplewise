// src/pages/Dashboard/employeeDashboard.jsx
import React from "react";
import { Link } from "react-router-dom";
import useAuth from "../../auth/useAuth.js";

export default function EmployeeDashboard() {
    const { user } = useAuth();

    return (
        <section className="space-y-6">
            <header>
                <h1 className="text-2xl font-semibold">Welcome{user?.email ? `, ${user.email}` : ""}</h1>
                <p className="text-onSurface/70">Your snapshot and quick actions.</p>
            </header>

            {/* Quick actions */}
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
                <Link to="/myinfo" className="rounded-xl border p-4 hover:bg-surface/60">
                    <h3 className="font-medium">My Info</h3>
                    <p className="text-sm text-onSurface/70">Update personal & contact details</p>
                </Link>

                <Link to="/support" className="rounded-xl border p-4 hover:bg-surface/60">
                    <h3 className="font-medium">Support</h3>
                    <p className="text-sm text-onSurface/70">HR cases, certifications & work auth</p>
                </Link>

                <Link to="/logout" className="rounded-xl border p-4 hover:bg-surface/60">
                    <h3 className="font-medium">Sign out</h3>
                    <p className="text-sm text-onSurface/70">End your session safely</p>
                </Link>
            </div>

            {/* Example “profile card” */}
            <div className="rounded-xl border p-4">
                <h2 className="mb-2 text-lg font-semibold">Profile</h2>
                <div className="flex items-center gap-4">
                    {/* Use <img />, not <image /> */}
                    <img
                        src="/vite.svg"
                        alt="Avatar"
                        className="h-12 w-12 rounded-full border"
                    />
                    <div>
                        <div className="font-medium">{user?.email || "Employee"}</div>
                        <div className="text-sm text-onSurface/70">
                            Roles: {Array.isArray(user?.roles) ? user.roles.join(", ") : "—"}
                        </div>
                    </div>
                </div>
            </div>
        </section>
    );
}
