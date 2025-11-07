import { memo } from "react";
import { Card, CardContent } from "@/components/ui/card";
import { ArrowDownRight, ArrowUpRight, Minus, BarChart3 } from "lucide-react";

/**
 * StatTile
 * A clean, compact metric card with optional icon and change indicator.
 *
 * Props
 * - label: string – Caption above the value
 * - value: string | number – Main value (formatted or raw)
 * - change: number | string – Delta vs prior period (number or pre-formatted string)
 * - changeLabel: string – e.g., "vs last week"
 * - icon: React.ElementType – Lucide or any icon component (default BarChart3)
 * - onClick: () => void – Optional click handler
 */

function Trend({ change }) {
    if (change === undefined || change === null || change === "") return null;
    if (typeof change === "number") {
        if (change === 0) {
            return (
                <span className="inline-flex items-center gap-1 rounded-full bg-muted px-2 py-0.5 text-xs font-medium ring-1 ring-inset ring-muted-foreground/20 text-muted-foreground">
                    <Minus className="h-3.5 w-3.5" />
                    0
                </span>
            );
        }
        const up = change > 0;
        return (
            <span
                className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-medium ring-1 ring-inset ${up ? "bg-emerald-50 text-emerald-700 ring-emerald-200" : "bg-red-50 text-red-700 ring-red-200"
                    }`}
            >
                {up ? <ArrowUpRight className="h-3.5 w-3.5" /> : <ArrowDownRight className="h-3.5 w-3.5" />}
                {up ? "+" : ""}
                {change}
            </span>
        );
    }
    const down = /^-/.test(String(change));
    return (
        <span
            className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-medium ring-1 ring-inset ${down ? "bg-red-50 text-red-700 ring-red-200" : "bg-emerald-50 text-emerald-700 ring-emerald-200"
                }`}
        >
            {down ? <ArrowDownRight className="h-3.5 w-3.5" /> : <ArrowUpRight className="h-3.5 w-3.5" />}
            {String(change)}
        </span>
    );
}

function StatTileBase({ label, value, change, changeLabel, icon: Icon = BarChart3, onClick }) {
    return (
        <Card
            className={`h-full transition hover:shadow-md ${onClick ? "cursor-pointer" : ""}`}
            onClick={onClick}
            role={onClick ? "button" : undefined}
            tabIndex={onClick ? 0 : undefined}
        >
            <CardContent className="flex items-center gap-4 p-4">
                <div className="grid h-12 w-12 place-items-center rounded-2xl bg-muted">
                    <Icon className="h-6 w-6 text-muted-foreground" />
                </div>
                <div className="flex-1">
                    <div className="text-xs font-medium uppercase tracking-wide text-muted-foreground">{label}</div>
                    <div className="mt-1 text-2xl font-semibold leading-none tracking-tight">{value ?? "—"}</div>
                    <div className="mt-2 flex items-center gap-2 text-xs text-muted-foreground">
                        <Trend change={change} />
                        {changeLabel ? <span className="whitespace-nowrap">{changeLabel}</span> : null}
                    </div>
                </div>
            </CardContent>
        </Card>
    );
}

export default memo(StatTileBase);
