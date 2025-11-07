// Front End/peoplewiseAI-react/src/auth/AuthContext.jsx
import React, { createContext, useContext, useEffect, useMemo, useState } from "react";
import { login as apiLogin, logout as apiLogout, getMe } from "../query/auth.js";


const AuthContext = createContext(null);

export function AuthProvider({ children }) {
    const [user, setUser] = useState(null);
    const [initializing, setInitializing] = useState(true);
    const [error, setError] = useState("");

    // try load current user on mount (if token exists)
    useEffect(() => {
        let cancelled = false;
        (async () => {
            try {
                await getMe().then((u) => {
                    if (!cancelled) setUser(u);
                });
            } catch {
                if (!cancelled) setUser(null);
            } finally {
                if (!cancelled) setInitializing(false);
            }
        })();
        return () => { cancelled = true; };
    }, []);

    async function signIn(email, password) {
        setError("");
        await apiLogin(email, password);  // sets tokens in localStorage (your api/auth.js)
        const u = await getMe();          // fetch profile
        setUser(u);
        return u;
    }

    async function signOut() {
        try {
            await apiLogout();
        } finally {
            setUser(null);
        }
    }

    const value = useMemo(() => ({
        user,
        initializing,
        error,
        setError,
        signIn,
        signOut,
        refreshMe: async () => {
            const u = await getMe();
            setUser(u);
            return u;
        },
    }), [user, initializing, error]);

    return <AuthContext.Provider value={value}>{children}</AuthContext.Provider>;
}

export function useAuthContext() {
    const ctx = useContext(AuthContext);
    if (!ctx) throw new Error("useAuthContext must be used inside <AuthProvider>");
    return ctx;
}
