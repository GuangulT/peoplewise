// src/components/AuthGate.jsx
import { Navigate, useLocation, useMatches, Outlet } from "react-router-dom";
import useAuth from "../auth/useAuth.js";

export default function AuthGate() {
    const { user, initializing } = useAuth();
    const location = useLocation();
    const matches = useMatches();

    if (initializing) {
        return <div style={{ padding: 16 }}>Checking session…</div>;
    }

    if (!user) {
        const returnTo = encodeURIComponent(location.pathname + location.search);
        return <Navigate to={`/login?returnTo=${returnTo}`} replace />;
    }

    // Read required roles from the deepest matched route's handle.roles
    const requiredRoles =
        matches
            .map(m => m.handle?.roles)
            .filter(Boolean)
            .at(-1) || null;

    if (requiredRoles && !requiredRoles.some(r => user.roles?.includes(r))) {
        return <Navigate to="/" replace />;
    }

    return <Outlet />;
}
