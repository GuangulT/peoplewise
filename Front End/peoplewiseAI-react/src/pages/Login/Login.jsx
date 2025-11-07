// src/pages/Login/Login.jsx
import { useState } from "react";
import { useNavigate, useLocation } from "react-router-dom";
import useAuth from "../../auth/useAuth.js"; // <-- if your hook is a default export, change to: import useAuth from "../../auth/useAuth.js";

export default function Login() {
    const [form, setForm] = useState({ email: "", password: "" });
    const [busy, setBusy] = useState(false);
    const [error, setError] = useState(null);

    const { signIn } = useAuth(); // expects { signIn } from the hook
    const navigate = useNavigate();
    const location = useLocation();

    // optional: honor ?returnTo=/path or a react-router "from" state
    const search = new URLSearchParams(location.search);
    const returnTo = search.get("returnTo");
    const fallbackFrom = location.state?.from?.pathname;
    const next = returnTo || fallbackFrom || "/";

    async function handleSubmit(e) {
        e.preventDefault();
        setBusy(true);
        setError(null);
        try {
            await signIn(form.email, form.password);
            navigate(next, { replace: true });
        } catch (err) {
            setError(err?.message || "Login failed");
        } finally {
            setBusy(false);
        }
    }

    return (
        <main className="flex min-h-screen items-center justify-center">
            <form
                className="shadow-card flex w-80 flex-col gap-4 rounded-xl bg-surface p-6"
                onSubmit={handleSubmit}
            >
                <h1 className="text-center text-xl font-semibold">Sign in</h1>

                <label className="flex flex-col gap-1">
                    <span>Email</span>
                    <input
                        className="rounded border border-slate-300 px-3 py-2 invalid:border-red-500 focus:outline-none focus:ring-2 focus:ring-primary/60"
                        type="email"
                        autoComplete="username"
                        required
                        value={form.email}
                        onChange={(e) => setForm((s) => ({ ...s, email: e.target.value }))}
                    />
                </label>

                <label className="flex flex-col gap-1">
                    <span>Password</span>
                    <input
                        className="rounded border border-slate-300 px-3 py-2 focus:outline-none focus:ring-2 focus:ring-primary/60"
                        type="password"
                        autoComplete="current-password"
                        required
                        value={form.password}
                        onChange={(e) => setForm((s) => ({ ...s, password: e.target.value }))}
                    />
                </label>

                {error && <p className="text-red-600 text-sm">{error}</p>}

                <button
                    className="btn btn-primary mt-2"
                    type="submit"
                    disabled={busy || !form.email || !form.password}
                >
                    {busy ? "Signing in..." : "Sign in"}
                </button>
            </form>
        </main>
    );
}
