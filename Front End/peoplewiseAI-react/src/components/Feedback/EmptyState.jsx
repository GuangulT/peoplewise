// src/components/Feedback/EmptyState.jsx
import React from "react";

export default function EmptyState({ title = "Nothing here yet", description, action }) {
    return (
        <div className="flex flex-col items-center justify-center gap-2 rounded border p-6 text-center">
            <h3 className="text-lg font-semibold">{title}</h3>
            {description && <p className="max-w-prose text-sm text-onSurface/70">{description}</p>}
            {action}
        </div>
    );
}
