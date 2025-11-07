// src/components/Feedback/InlineError.jsx
import React from "react";

export default function InlineError({ error }) {
    if (!error) return null;
    const text =
        typeof error === "string"
            ? error
            : error?.message || error?.detail || String(error);
    return (
        <div className="rounded border border-red-300 bg-red-50 p-2 text-sm text-red-700">
            {text}
        </div>
    );
}
