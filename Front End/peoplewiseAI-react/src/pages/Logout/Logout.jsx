// src/pages/Logout/Logout.jsx
import { useEffect, useState } from "react";
import { Navigate } from "react-router-dom";
import useAuth from "../../auth/useAuth.js";
import useConfirm from "../../components/Feedback/useConfirm.js"; 

export default function Logout() {
    const { signOut } = useAuth();
    const { confirm, Confirm } = useConfirm();
    const [shouldLogout, setShouldLogout] = useState(false);

    useEffect(() => {
        (async () => {
            const ok = await confirm({
                title: "Log out?",
                message: "Are you sure you want to log out?",
                confirmText: "Yes, Log Out",
                cancelText: "Cancel",
                danger: false,
            });
            if (ok) {
                await signOut();
                setShouldLogout(true);
            } else {
                // User canceled — just stay where they are (navigate back)
                window.history.back();
            }
        })();
    }, [confirm, signOut]);

    if (shouldLogout) return <Navigate to="/login" replace />;

    return (
        <>
            <Confirm />
            <div className="flex h-screen items-center justify-center">
                <p className="text-lg text-gray-600">Preparing to log you out…</p>
            </div>
        </>
    );
}
