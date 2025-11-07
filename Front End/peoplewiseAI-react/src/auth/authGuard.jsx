// src/auth/authGuard.jsx
import React from "react";
import { Navigate, Outlet, useLocation, useMatches } from "react-router-dom";
import useAuth from "./useAuth.js";

/**
 * Protects routes by:
 *  - ensuring the user is signed in
 *  - reading required roles from the current route's handle.roles (React Router)
 */
export default function AuthGuard() {
    const { user, initializing } = useAuth();
    const location = useLocation();
    const matches = useMatches();

    // Read the deepest matched route's handle.roles if present
    const requiredRoles =
        matches
            .map(m => m.handle?.roles)
            .filter(Boolean)
            .at(-1) || null;

    if (initializing) {
        // Optional: customize this with a spinner component
        return <div style={{ padding: 16 }}>Loading…</div>;
    }

    if (!user) {
        const returnTo = encodeURIComponent(location.pathname + location.search);
        return <Navigate to={`/login?returnTo=${returnTo}`} replace />;
    }

    if (requiredRoles && !requiredRoles.some(r => user.roles?.includes(r))) {
        // Not authorized → redirect to dashboard (or show 403 page)
        return <Navigate to="/" replace />;
    }

    return <Outlet />;
}
