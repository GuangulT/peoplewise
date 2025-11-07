import { memo, useMemo } from "react";
import { Card, CardHeader, CardTitle, CardContent } from "@/components/ui/card";
import { ArrowUpRight, ArrowDownRight } from "lucide-react";
import {
    LineChart,
    Line,
    ResponsiveContainer,
    Tooltip as RechartsTooltip,
    XAxis,
    YAxis,
} from "recharts";

/**
 * KPIChart
 * A compact KPI tile with a sparkline. Built for Peoplewise dashboards.
 *
 * Props
 * - title: string – Label shown at the top
 * - value: string | number – Main metric value (already formatted or raw)
 * - delta: number | string – Change vs prior period (can be % or absolute). If number, >0 up, <0 down.
 * - data: Array<{ x?: string|number, y?: number } & Record<string, any>> – Chart data
 * - xKey: string – Key for x-axis values (default: "x")
 * - yKey: string – Key for y-axis values (default: "y")
 * - formatValue: (v:any)=>string – Formats the main value (default passthrough)
 * - height: number – Pixel height for the chart area (default 80)
 * - loading: boolean – Show skeleton state (default false)
 */

const numberOrString = (v) => (typeof v === "number" ? v.toString() : v ?? "—");

function TrendBadge({ delta }) {
    if (delta === undefined || delta === null || delta === "") return null;
    const n = typeof delta === "number" ? delta : Number.NaN;
    const isUp = !Number.isNaN(n) ? n > 0 : /^\+/.test(String(delta));
    const isDown = !Number.isNaN(n) ? n < 0 : /^-/.test(String(delta));
    const Icon = isDown ? ArrowDownRight : ArrowUpRight;
    const text = typeof delta === "number" ? `${delta > 0 ? "+" : ""}${delta}` : String(delta);

    return (
        <span
            className={`inline-flex items-center gap-1 rounded-full px-2 py-0.5 text-xs font-medium ring-1 ring-inset ${isDown
                    ? "bg-red-50 text-red-700 ring-red-200"
                    : "bg-emerald-50 text-emerald-700 ring-emerald-200"
                }`}
        >
            <Icon className="h-3.5 w-3.5" aria-hidden />
            {text}
        </span>
    );
}

function EmptyState() {
    return (
        <div className="flex h-[80px] items-center justify-center rounded-md border border-dashed text-xs text-muted-foreground">
            No data
        </div>
    );
}

function LoadingState({ height = 80 }) {
    return (
        <div className="animate-pulse space-y-3">
            <div className="h-4 w-24 rounded bg-muted" />
            <div className="flex items-baseline gap-2">
                <div className="h-7 w-28 rounded bg-muted" />
                <div className="h-5 w-14 rounded bg-muted" />
            </div>
            <div className="rounded-md bg-muted" style={{ height }} />
        </div>
    );
}

function KPIChartBase({
    title,
    value,
    delta,
    data = [],
    xKey = "x",
    yKey = "y",
    formatValue = (v) => v,
    height = 80,
    loading = false,
}) {
    const sanitized = useMemo(
        () =>
            (Array.isArray(data) ? data : []).map((d, i) => ({
                x: d?.[xKey] ?? i,
                y: Number.isFinite(d?.[yKey]) ? Number(d[yKey]) : null,
            })),
        [data, xKey, yKey]
    );

    return (
        <Card className="h-full">
            <CardHeader className="pb-2">
                <div className="flex items-start justify-between gap-2">
                    <CardTitle className="text-sm font-medium text-muted-foreground">
                        {title}
                    </CardTitle>
                    <TrendBadge delta={delta} />
                </div>
            </CardHeader>
            <CardContent className="space-y-3">
                {loading ? (
                    <LoadingState height={height} />
                ) : (
                    <>
                        <div className="flex items-baseline gap-2">
                            <div className="text-2xl font-semibold tracking-tight">
                                {numberOrString(formatValue(value))}
                            </div>
                        </div>
                        {sanitized.length === 0 || sanitized.every((d) => d.y === null) ? (
                            <EmptyState />)
                            : (
                                <div className="h-[80px] w-full" style={{ height }}>
                                    <ResponsiveContainer width="100%" height="100%">
                                        <LineChart data={sanitized} margin={{ top: 4, right: 0, left: 0, bottom: 0 }}>
                                            <XAxis dataKey="x" hide tickLine={false} axisLine={false} />
                                            <YAxis hide domain={["auto", "auto"]} />
                                            <RechartsTooltip
                                                cursor={{ strokeDasharray: "3 3" }}
                                                content={({ active, payload, label }) => {
                                                    if (!active || !payload?.length) return null;
                                                    const p = payload[0]?.payload;
                                                    return (
                                                        <div className="rounded-md border bg-background px-2 py-1 text-xs shadow">
                                                            <div className="font-medium">{String(label)}</div>
                                                            <div className="text-muted-foreground">{p?.y}</div>
                                                        </div>
                                                    );
                                                }}
                                            />
                                            <Line type="monotone" dataKey="y" dot={false} strokeWidth={2} />
                                        </LineChart>
                                    </ResponsiveContainer>
                                </div>
                            )}
                    </>
                )}
            </CardContent>
        </Card>
    );
}

export default memo(KPIChartBase);
