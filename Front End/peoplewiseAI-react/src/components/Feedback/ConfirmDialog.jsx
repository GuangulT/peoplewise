// src/components/Feedback/ConfirmDialog.jsx
import React from "react";

export default function ConfirmDialog({
    open,
    title = "Are you sure?",
    message = "This action cannot be undone.",
    confirmText = "Delete",
    cancelText = "Cancel",
    onConfirm,
    onCancel,
    busy = false,
    danger = true,
}) {
    if (!open) return null;

    return (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
            <div className="w-full max-w-md rounded-lg bg-surface p-5 shadow-xl">
                <h3 className="mb-2 text-lg font-semibold">{title}</h3>
                <p className="mb-4 text-sm text-onSurface/70">{message}</p>
                <div className="flex items-center justify-end gap-2">
                    <button
                        type="button"
                        disabled={busy}
                        onClick={onCancel}
                        className="rounded px-4 py-2 text-sm"
                    >
                        {cancelText}
                    </button>
                    <button
                        type="button"
                        disabled={busy}
                        onClick={onConfirm}
                        className={[
                            "rounded px-4 py-2 text-sm text-white",
                            danger ? "bg-red-600 hover:bg-red-700 disabled:bg-red-400" : "bg-primary hover:bg-primary/90 disabled:bg-primary/60",
                        ].join(" ")}
                    >
                        {busy ? "Working…" : confirmText}
                    </button>
                </div>
            </div>
        </div>
    );
}
