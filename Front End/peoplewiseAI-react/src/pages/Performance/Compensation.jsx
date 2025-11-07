/* eslint-disable react-hooks/exhaustive-deps */
import React, { useEffect, useMemo, useState } from "react";
import {
    Box, Card, CardContent, Container, Grid, Stack, Typography,
    Button, TextField, MenuItem, Chip, Tooltip as MuiTooltip
} from "@mui/material";
import { DataGrid } from "@mui/x-data-grid";
import AttachMoneyIcon from "@mui/icons-material/AttachMoney";
import TrendingUpIcon from "@mui/icons-material/TrendingUp";
import ScatterPlotIcon from "@mui/icons-material/ScatterPlot";
import LeaderboardIcon from "@mui/icons-material/Leaderboard";
import {
    ResponsiveContainer, CartesianGrid, XAxis, YAxis, Tooltip,
    Legend, ScatterChart, Scatter, LineChart, Line, BarChart, Bar, Cell, PieChart, Pie
} from "recharts";

/* ---------------- config & helpers ---------------- */
const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

function authHeaders() {
    const token = localStorage.getItem("access_token");
    return token ? { Authorization: `Bearer ${token}` } : {};
}
async function apiGet(path, params = {}) {
    const qs = new URLSearchParams(
        Object.fromEntries(Object.entries(params).filter(([, v]) => v !== "" && v != null))
    );
    const url = `${API}${path}${qs.toString() ? `?${qs}` : ""}`;
    const res = await fetch(url, { headers: { ...authHeaders() }, credentials: "include" });
    let payload = null;
    try { payload = await res.json(); } catch { /* no-op */ }
    if (!res.ok) {
        const msg = payload?.detail || payload?.message || `${res.status} ${res.statusText}`;
        throw new Error(msg);
    }
    return payload;
}
const fmtMoney = (n) =>
    n == null || Number.isNaN(Number(n)) ? "—" : `$${Number(n).toLocaleString()}`;
const safeMoney = (v) =>
    v == null || Number.isNaN(Number(v)) ? "—" : `$${Number(v).toLocaleString()}`;
const safeFixed = (v, d = 1) =>
    v == null || Number.isNaN(Number(v)) ? "—" : Number(v).toFixed(d);

const COLORS = ["#1976d2", "#26A69A", "#FF7043", "#d32f2f", "#7B1FA2", "#0097A7", "#9CCC65", "#AB47BC", "#FFA726", "#26C6DA"];

/* ---------------- small UI ---------------- */
function KPICard({ icon, label, value, color }) {
    return (
        <Card sx={{ height: 90, bgcolor: color + "10", borderLeft: `5px solid ${color}` }}>
            <CardContent sx={{ py: 1.25 }}>
                <Stack direction="row" spacing={1.5} alignItems="center">
                    <Box sx={{ color }}>{icon}</Box>
                    <Box>
                        <Typography variant="overline" color="text.secondary">
                            {label}
                        </Typography>
                        <Typography variant="h6" sx={{ lineHeight: 1.2 }}>
                            {value ?? "—"}
                        </Typography>
                    </Box>
                </Stack>
            </CardContent>
        </Card>
    );
}
function FiltersBar({ filters, setFilters, onApply, loading }) {
    return (
        <Card sx={{ height: 110 }}>
            <CardContent sx={{ py: 1.25 }}>
                <Stack direction={{ xs: "column", sm: "row" }} spacing={1.5} alignItems="center" flexWrap="wrap" useFlexGap>
                    <TextField
                        label="From" type="date" size="small" sx={{ minWidth: 100 }}
                        value={filters.from} onChange={(e) => setFilters((f) => ({ ...f, from: e.target.value }))}
                        InputLabelProps={{ shrink: true }}
                    />
                    <TextField
                        label="To" type="date" size="small" sx={{ minWidth: 100 }}
                        value={filters.to} onChange={(e) => setFilters((f) => ({ ...f, to: e.target.value }))}
                        InputLabelProps={{ shrink: true }}
                    />
                    <TextField
                        label="Department" select size="small" sx={{ minWidth: 130 }}
                        value={filters.dept} onChange={(e) => setFilters((f) => ({ ...f, dept: e.target.value }))}
                    >
                        <MenuItem value="">All</MenuItem>
                        <MenuItem value="Engineering">Engineering</MenuItem>
                        <MenuItem value="Marketing">Marketing</MenuItem>
                        <MenuItem value="Sales">Sales</MenuItem>
                        <MenuItem value="Human Resources">Human Resources</MenuItem>
                        <MenuItem value="Support">Support</MenuItem>
                        <MenuItem value="Finance">Finance</MenuItem>
                    </TextField>
                    <Button variant="contained" onClick={onApply} disabled={loading} sx={{ minWidth: 110 }}>
                        {loading ? "Loading…" : "Apply"}
                    </Button>
                </Stack>
            </CardContent>
        </Card>
    );
}

/* ---------------- main page ---------------- */
export default function Compensation() {
    const [filters, setFilters] = useState({ from: "", to: "", dept: "" });
    const [applied, setApplied] = useState({ from: "", to: "", dept: "" });
    const [loading, setLoading] = useState(false);
    const [err, setErr] = useState("");

    const [rows, setRows] = useState([]);

    const paid = useMemo(() => rows.filter(r => r.salary != null), [rows]);
    const scored = useMemo(() => rows.filter(r => Number.isFinite(Number(r.avg_score))), [rows]);
    const paidAndScored = useMemo(
        () => rows.filter(r => r.salary != null && Number.isFinite(Number(r.avg_score))),
        [rows]
    );

    // KPIs (same cards, unchanged)
    const { paidCount, medianSalary, medianScore, corr } = useMemo(() => {
        const paidSalaries = paid.map(r => Number(r.salary)).sort((a, b) => a - b);
        const scoresOnly = paidAndScored.map(r => Number(r.avg_score)).sort((a, b) => a - b);

        const median = (arr) => {
            if (!arr.length) return 0;
            const m = Math.floor(arr.length / 2);
            return arr.length % 2 ? arr[m] : (arr[m - 1] + arr[m]) / 2;
        };

        // Pearson correlation (score vs salary)
        const xs = paidAndScored.map(r => Number(r.avg_score));
        const ys = paidAndScored.map(r => Number(r.salary));
        const n = xs.length;
        let r = 0;
        if (n >= 2) {
            const mean = (a) => a.reduce((s, v) => s + v, 0) / a.length;
            const mx = mean(xs), my = mean(ys);
            const num = xs.reduce((s, x, i) => s + (x - mx) * (ys[i] - my), 0);
            const den = Math.sqrt(
                xs.reduce((s, x) => s + (x - mx) ** 2, 0) * ys.reduce((s, y) => s + (y - my) ** 2, 0)
            );
            r = den ? num / den : 0;
        }

        return {
            paidCount: paidSalaries.length,
            medianSalary: median(paidSalaries),
            medianScore: median(scoresOnly),
            corr: r
        };
    }, [paid, paidAndScored]);

    // role bar (left) — unchanged
    const roleData = useMemo(() => {
        const byRole = {};
        for (const r of paid) {
            const key = r.job_title || "—";
            if (!byRole[key]) byRole[key] = { role: key, employees: 0, avgSalary: 0, totalSalary: 0 };
            byRole[key].employees += 1;
            byRole[key].totalSalary += Number(r.salary);
        }
        const arr = Object.values(byRole).map(d => ({ ...d, avgSalary: d.employees ? d.totalSalary / d.employees : 0 }));
        return arr.sort((a, b) => b.avgSalary - a.avgSalary).slice(0, 8);
    }, [paid]);

    // scatter (right) — unchanged
    const scatterData = useMemo(() => {
        return paidAndScored.map(r => ({
            x: Number(r.avg_score),     // Score on X
            y: Number(r.salary),        // Salary on Y
            employee: r.employee,
            role: r.job_title
        }));
    }, [paidAndScored]);

    const regressionLine = useMemo(() => {
        if (scatterData.length < 2) return [];
        const xs = scatterData.map(p => p.x);
        const ys = scatterData.map(p => p.y);
        const n = xs.length;
        const mean = (a) => a.reduce((s, v) => s + v, 0) / a.length;
        const mx = mean(xs), my = mean(ys);
        const num = xs.reduce((s, x, i) => s + (x - mx) * (ys[i] - my), 0);
        const den = xs.reduce((s, x) => s + (x - mx) ** 2, 0) || 1;
        const m = num / den;
        const b = my - m * mx;
        const minX = Math.min(...xs), maxX = Math.max(...xs);
        return [
            { x: minX, y: m * minX + b },
            { x: maxX, y: m * maxX + b },
        ];
    }, [scatterData]);

    // NEW: middle pie — “Salary Budget by Score Band”
    const pieData = useMemo(() => {
        // use only paid & scored people
        const buckets = {
            "<7.0": 0,
            "7.0–7.9": 0,
            "8.0–8.9": 0,
            "9.0–10": 0,
        };
        for (const r of paidAndScored) {
            const s = Number(r.avg_score);
            const sal = Number(r.salary);
            if (!Number.isFinite(s) || !Number.isFinite(sal)) continue;
            if (s < 7) buckets["<7.0"] += sal;
            else if (s < 8) buckets["7.0–7.9"] += sal;
            else if (s < 9) buckets["8.0–8.9"] += sal;
            else buckets["9.0–10"] += sal;
        }
        return Object.entries(buckets).map(([name, value]) => ({ name, value }));
    }, [paidAndScored]);

    // TABLE: columns with safe guards for “$ per score” and “Outlier?”
    const columns = useMemo(() => ([
        { field: "employee", headerName: "Employee", flex: 1, minWidth: 180 },
        { field: "job_title", headerName: "Role", flex: 1, minWidth: 180 },

        {
            field: "salary",
            headerName: "Salary",
            width: 140,
            valueFormatter: (p) => safeMoney(p?.value),
            sortComparator: (a, b) =>
                (Number.isFinite(Number(a)) ? Number(a) : -Infinity) -
                (Number.isFinite(Number(b)) ? Number(b) : -Infinity),
            renderCell: (p) => {
                const val = p?.value;
                if (val == null) return <Chip size="small" label="—" variant="outlined" />;
                return <Chip size="small" label={safeMoney(val)} color="primary" variant="outlined" />;
            },
        },

        {
            field: "avg_score",
            headerName: "Avg Score",
            width: 120,
            valueFormatter: (p) => safeFixed(p?.value, 1),
            renderCell: (p) => {
                const val = Number(p?.value);
                if (!Number.isFinite(val)) return <Chip size="small" label="—" variant="outlined" />;
                const color = val >= 9 ? "success" : val >= 8 ? "primary" : val >= 7 ? "warning" : "default";
                return <Chip size="small" label={val.toFixed(1)} color={color} variant="outlined" />;
            },
        },

        {
            field: "value_density",
            headerName: "$ per score",
            width: 130,
            valueGetter: (p) => {
                const s = Number(p?.row?.salary);
                const sc = Number(p?.row?.avg_score);
                return Number.isFinite(s) && Number.isFinite(sc) && sc > 0 ? s / sc : null;
            },
            valueFormatter: (p) => (p?.value == null ? "—" : `$${Math.round(p.value).toLocaleString()}`),
            renderCell: (p) =>
                p?.value == null
                    ? <Chip size="small" label="—" variant="outlined" />
                    : <Chip size="small" label={`$${Math.round(p.value).toLocaleString()}`} color="info" variant="outlined" />,
        },

        {
            field: "outlier",
            headerName: "Outlier?",
            width: 160,
            valueGetter: (p) => {
                const s = Number(p?.row?.salary);
                const sc = Number(p?.row?.avg_score);
                if (!Number.isFinite(s) || !Number.isFinite(sc) || !medianSalary) return "";
                if (sc <= 7 && s >= medianSalary * 1.25) return "High $ / Low score";
                if (sc >= 9 && s <= medianSalary * 0.75) return "Low $ / High score";
                return "";
            },
            renderCell: (p) =>
                p?.value
                    ? <Chip size="small" color="error" label={p.value} />
                    : <Chip size="small" variant="outlined" label="—" />,
        },
    ]), [medianSalary]);

    async function load() {
        setLoading(true); setErr("");
        try {
            const data = await apiGet("/api/v1/performance/compensation", applied);
            const arr = Array.isArray(data) ? data : [];
            setRows(arr.map((r, i) => ({ id: r.employee_id ?? i + 1, ...r })));
        } catch (e) {
            setErr(e.message || String(e));
            setRows([]);
        } finally {
            setLoading(false);
        }
    }
    useEffect(() => { load(); }, [applied]);

    return (
        <Container maxWidth="xl" sx={{ px: { xs: 1, sm: 2 } }}>
            {/* ------- CARDS + FILTERS (unchanged) ------- */}
            <Stack direction={{ xs: "column-reverse", md: "row" }} spacing={2} sx={{ mb: 2 }} alignItems="stretch">
                <Box sx={{ flex: "1 1 auto" }}>
                    <Card sx={{ height: 110, width: 790 }}>
                        <CardContent sx={{ py: 1.15 }}>
                            <Grid container spacing={1.5}>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard icon={<AttachMoneyIcon />} label="TOTAL SALARIES" value={paidCount} color="#1976d2" />
                                </Grid>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard icon={<TrendingUpIcon />} label="MEDIAN" value={fmtMoney(medianSalary)} color="#26A69A" />
                                </Grid>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard icon={<LeaderboardIcon />} label="MEDIAN SCORE" value={medianScore ? medianScore.toFixed(1) : "—"} color="#7B1FA2" />
                                </Grid>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard icon={<ScatterPlotIcon />} label="SALARY↔SCORE" value={Number.isFinite(corr) ? corr.toFixed(2) : "—"} color="#FF7043" />
                                </Grid>
                            </Grid>
                        </CardContent>
                    </Card>
                </Box>

                <Box sx={{ minWidth: { md: 635 }, width: { md: 390 } }}>
                    <FiltersBar
                        filters={filters}
                        setFilters={setFilters}
                        loading={loading}
                        onApply={() => setApplied(filters)}
                    />
                    {err && <Typography variant="caption" color="error" sx={{ mt: 1, display: "block" }}>{err}</Typography>}
                </Box>
            </Stack>

            {/* ------- ROW 1: Left (Roles) · Middle (Pie) · Right (Scatter) ------- */}
            <Grid container spacing={3} sx={{ mb: 2 }}>
                {/* LEFT: Top Roles by Avg Salary (unchanged) */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 430, width: 440 }}>
                        <CardContent sx={{ height: 1 }}>
                            <Stack direction="row" alignItems="center" justifyContent="space-between" sx={{ mb: 1 }}>
                                <Typography variant="subtitle1">Top Roles by Avg Salary</Typography>
                                <Typography variant="caption" color="text.secondary">Top 8 roles</Typography>
                            </Stack>
                            <ResponsiveContainer width="100%" height="85%">
                                <BarChart data={roleData} layout="vertical" margin={{ top: 8, right: 16, left: 16, bottom: 8 }}>
                                    <CartesianGrid strokeDasharray="3 3" />
                                    <XAxis type="number" tickFormatter={(v) => `$${(v / 1000).toFixed(0)}k`} />
                                    <YAxis type="category" dataKey="role" width={160} />
                                    <Tooltip formatter={(v) => fmtMoney(Number(v))} />
                                    <Legend />
                                    <Bar dataKey="avgSalary" name="Avg Salary" radius={[0, 6, 6, 0]}>
                                        {roleData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                                    </Bar>
                                </BarChart>
                            </ResponsiveContainer>
                            {!roleData.length && <Typography variant="body2" color="text.secondary">No data</Typography>}
                        </CardContent>
                    </Card>
                </Grid>

                {/* MIDDLE: NEW PIE (different parameter) */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 430, width: 490 }}>
                        <CardContent sx={{ height: 1 }}>
                            <Stack direction="row" alignItems="center" justifyContent="space-between" sx={{ mb: 1 }}>
                                <Typography variant="subtitle1">Salary Budget by Score Band</Typography>
                                <Typography variant="caption" color="text.secondary">Share of total salary</Typography>
                            </Stack>
                            <ResponsiveContainer width="100%" height="85%">
                                <PieChart>
                                    <Pie
                                        data={pieData}
                                        dataKey="value"
                                        nameKey="name"
                                        cx="50%"
                                        cy="50%"
                                        outerRadius={120}
                                        label={({ name, percent }) => `${name}: ${(percent * 100).toFixed(0)}%`}
                                    >
                                        {pieData.map((_, i) => <Cell key={i} fill={COLORS[i % COLORS.length]} />)}
                                    </Pie>
                                    <Tooltip formatter={(v, n) => n === "value" ? fmtMoney(v) : v} />
                                    <Legend />
                                </PieChart>
                            </ResponsiveContainer>
                            {!pieData.some(d => d.value > 0) && <Typography variant="body2" color="text.secondary">No data</Typography>}
                        </CardContent>
                    </Card>
                </Grid>

                {/* RIGHT: Salary vs Performance (unchanged) */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 430, width: 430 }}>
                        <CardContent sx={{ height: 1 }}>
                            <Stack direction="row" alignItems="center" justifyContent="space-between" sx={{ mb: 1 }}>
                                <Typography variant="subtitle1">Salary vs Performance</Typography>
                                <Typography variant="caption" color="text.secondary">Hover for details</Typography>
                            </Stack>
                            <ResponsiveContainer width="100%" height="85%">
                                <ScatterChart margin={{ top: 8, right: 16, left: 8, bottom: 8 }}>
                                    <CartesianGrid strokeDasharray="3 3" />
                                    <XAxis type="number" dataKey="x" name="Avg Score" domain={[0, 10]} />
                                    <YAxis type="number" dataKey="y" name="Salary" tickFormatter={(v) => `$${(v / 1000).toFixed(0)}k`} />
                                    <Tooltip
                                        formatter={(val, name) => name === "y" ? fmtMoney(val) : val}
                                        labelFormatter={() => ""}
                                        contentStyle={{ borderRadius: 8 }}
                                    />
                                    <Legend />
                                    <Scatter name="Employee" data={scatterData} fill="#1976d2">
                                        {scatterData.map((_, i) => (
                                            <Cell key={i} fill={COLORS[i % COLORS.length]} />
                                        ))}
                                    </Scatter>
                                    {regressionLine.length === 2 && (
                                        <LineChart data={regressionLine}>
                                            <Line type="linear" dataKey="y" dot={false} stroke="#d32f2f" strokeWidth={2} />
                                        </LineChart>
                                    )}
                                </ScatterChart>
                            </ResponsiveContainer>
                            {!scatterData.length && <Typography variant="body2" color="text.secondary">No data</Typography>}
                        </CardContent>
                    </Card>
                </Grid>
            </Grid>

            {/* ------- ROW 2: Table ------- */}
            <Grid container spacing={3}>
                <Grid item xs={12}>
                    <Card sx={{ height: 560, width: 1410 }}>
                        <CardContent sx={{ height: 1 }}>
                            <Stack direction="row" alignItems="center" justifyContent="space-between" sx={{ mb: 1 }}>
                                <Typography variant="subtitle1">Compensation vs Performance (Detail)</Typography>
                                <MuiTooltip title="“$ per score” = Salary ÷ Avg Score (lower can imply higher efficiency for the same score)">
                                    <Chip size="small" label="What is $/score?" />
                                </MuiTooltip>
                            </Stack>
                            <div style={{ height: 450, width: "100%" }}>
                                <DataGrid
                                    rows={Array.isArray(rows) ? rows : []}
                                    columns={columns}
                                    getRowId={(r) => r?.id ?? `${r?.employee_id ?? Math.random()}`}
                                    loading={loading}
                                    pageSizeOptions={[10, 20, 50]}
                                    initialState={{
                                        pagination: { paginationModel: { pageSize: 10 } },
                                        sorting: { sortModel: [{ field: "salary", sort: "desc" }] },
                                    }}
                                    density="comfortable"
                                />
                            </div>
                            {!rows.length && !loading && <Typography variant="body2" color="text.secondary">No data</Typography>}
                        </CardContent>
                    </Card>
                </Grid>
            </Grid>
        </Container>
    );
}
