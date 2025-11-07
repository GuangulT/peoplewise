// src/components/ui/button.jsx
import React from "react";
import { cn } from "../../lib/utils.js"; // you already have this

const VARIANT = {
    default: "bg-slate-900 text-white hover:bg-slate-900/90",
    outline: "border border-slate-200 bg-white hover:bg-slate-50",
    ghost: "hover:bg-slate-100",
    destructive: "bg-red-600 text-white hover:bg-red-600/90",
    link: "underline underline-offset-4 text-slate-900 hover:no-underline",
};

const SIZE = {
    default: "h-10 px-4 py-2",
    sm: "h-9 px-3",
    lg: "h-11 px-6",
    icon: "h-10 w-10 p-0",
};

/**
 * Usage: import { Button } from "@/components/ui/button";
 */
const Button = React.forwardRef(function Button(
    { className, variant = "default", size = "default", asChild = false, ...props },
    ref
) {
    const Comp = asChild ? "span" : "button";
    return (
        <Comp
            ref={ref}
            className={cn(
                "inline-flex items-center justify-center whitespace-nowrap rounded-xl text-sm font-medium transition-colors",
                "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-offset-2",
                "disabled:pointer-events-none disabled:opacity-50",
                VARIANT[variant] ?? VARIANT.default,
                SIZE[size] ?? SIZE.default,
                className
            )}
            {...props}
        />
    );
});

export { Button };
