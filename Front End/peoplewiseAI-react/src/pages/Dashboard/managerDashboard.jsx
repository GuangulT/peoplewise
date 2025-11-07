// src/pages/Dashboard/managerDashboard.jsx
import React from "react";
import { Link } from "react-router-dom";
import useAuth from "../../auth/useAuth.js";
import useHasRole from "../../auth/useHasRole.js";

export default function ManagerDashboard() {
    const { user } = useAuth();
    const canHR = useHasRole(["hr", "admin"]); // matches your router handle roles

    return (
        <section className="space-y-6">
            <header>
                <h1 className="text-2xl font-semibold">Manager Dashboard</h1>
                <p className="text-onSurface/70">
                    Team overview, hiring, and performance shortcuts.
                </p>
            </header>

            {/* Manager quick links */}
            <div className="grid grid-cols-1 gap-4 sm:grid-cols-2 lg:grid-cols-3">
                <Link to="/" className="rounded-xl border p-4 hover:bg-surface/60">
                    <h3 className="font-medium">My Dashboard</h3>
                    <p className="text-sm text-onSurface/70">Back to overview</p>
                </Link>

                <Link to="/myinfo" className="rounded-xl border p-4 hover:bg-surface/60">
                    <h3 className="font-medium">My Info</h3>
                    <p className="text-sm text-onSurface/70">Personal & employment details</p>
                </Link>

                <Link to="/support" className="rounded-xl border p-4 hover:bg-surface/60">
                    <h3 className="font-medium">Support</h3>
                    <p className="text-sm text-onSurface/70">HR cases & requests</p>
                </Link>

                {canHR && (
                    <>
                        <Link to="/personnel" className="rounded-xl border p-4 hover:bg-surface/60">
                            <h3 className="font-medium">Personnel</h3>
                            <p className="text-sm text-onSurface/70">Directory, profiles & org chart</p>
                        </Link>

                        <Link to="/hiring" className="rounded-xl border p-4 hover:bg-surface/60">
                            <h3 className="font-medium">Hiring</h3>
                            <p className="text-sm text-onSurface/70">Jobs & candidates</p>
                        </Link>

                        <Link to="/performance/summary" className="rounded-xl border p-4 hover:bg-surface/60">
                            <h3 className="font-medium">Performance</h3>
                            <p className="text-sm text-onSurface/70">Reviews & analytics</p>
                        </Link>
                    </>
                )}

                <Link to="/logout" className="rounded-xl border p-4 hover:bg-surface/60">
                    <h3 className="font-medium">Sign out</h3>
                    <p className="text-sm text-onSurface/70">End your session safely</p>
                </Link>
            </div>

            {/* Manager “profile” */}
            <div className="rounded-xl border p-4">
                <h2 className="mb-2 text-lg font-semibold">Signed in</h2>
                <div className="flex items-center gap-4">
                    <img
                        src="/vite.svg"
                        alt="Avatar"
                        className="h-12 w-12 rounded-full border"
                    />
                    <div>
                        <div className="font-medium">{user?.email || "Manager"}</div>
                        <div className="text-sm text-onSurface/70">
                            Roles: {Array.isArray(user?.roles) ? user.roles.join(", ") : "—"}
                        </div>
                    </div>
                </div>
            </div>
        </section>
    );
}
