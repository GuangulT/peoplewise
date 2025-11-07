import React from "react";

export function Avatar({ className = "", children, ...props }) {
    return (
        <div className={`inline-flex items-center justify-center rounded-full bg-slate-200 ${className}`} {...props}>
            {children}
        </div>
    );
}

export function AvatarImage({ src, alt = "", className = "" }) {
    return <img src={src} alt={alt} className={`h-full w-full rounded-full object-cover ${className}`} />;
}

export function AvatarFallback({ children, className = "" }) {
    return <span className={`text-slate-700 ${className}`}>{children}</span>;
}
