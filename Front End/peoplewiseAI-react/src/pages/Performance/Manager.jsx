/* eslint-disable react-hooks/exhaustive-deps */
import React, { useEffect, useMemo, useState } from "react";
import {
    Box, Button, Card, CardContent, Container, Grid, MenuItem,
    Stack, TextField, Typography, Chip
} from "@mui/material";
import { DataGrid } from "@mui/x-data-grid";
import PeopleAltIcon from "@mui/icons-material/PeopleAlt";
import AssessmentIcon from "@mui/icons-material/Assessment";
import TrendingUpIcon from "@mui/icons-material/TrendingUp";
import StarRateIcon from "@mui/icons-material/StarRate";
import {
    ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid,
    Tooltip as RechartsTooltip, ErrorBar, ScatterChart, Scatter, ZAxis, Legend,
    PieChart, Pie, Cell
} from "recharts";

/* ---------------- API tiny helper (UNCHANGED) ---------------- */
const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
async function apiGet(path, params = {}) {
    const token = localStorage.getItem("access_token");
    const qs = new URLSearchParams(
        Object.fromEntries(Object.entries(params).filter(([, v]) => v !== "" && v != null)),
    );
    const url = `${API}${path}${qs.toString() ? `?${qs}` : ""}`;
    const res = await fetch(url, {
        headers: token ? { Authorization: `Bearer ${token}` } : {},
        credentials: "include",
    });
    let json = null; try { json = await res.json(); } catch { }
    if (!res.ok) throw new Error((json && (json.detail || json.message)) || `${res.status} ${res.statusText}`);
    return json;
}

/* ---------------- small UI bits (matches Summary) ---------------- */
function KPICard({ icon, label, value, suffix, color = "#1976d2" }) {
    return (
        <Card
            sx={{
                height: "100%",
                borderLeft: `5px solid ${color}`,
                bgcolor: `${color}10`,
            }}
        >
            <CardContent sx={{ py: 1.25 }}>
                <Stack direction="row" spacing={1.75} alignItems="center">
                    <Box sx={{ "& svg": { fontSize: 28 }, color }}>{icon}</Box>
                    <Box>
                        <Typography variant="overline" color="text.secondary">
                            {label}
                        </Typography>
                        <Typography variant="h6" sx={{ lineHeight: 1.1 }}>
                            {value ?? "—"}
                            {suffix || ""}
                        </Typography>
                    </Box>
                </Stack>
            </CardContent>
        </Card>
    );
}

function FiltersCard({ filters, setFilters, loading, onApply }) {
    return (
        <Card sx={{ height: "100%" }}>
            <CardContent sx={{ py: 1.25 }}>
                <Stack direction={{ xs: "column", sm: "row" }} spacing={1.5} alignItems="center" useFlexGap>
                    <TextField
                        label="From" type="date" size="small" value={filters.from}
                        onChange={(e) => setFilters(f => ({ ...f, from: e.target.value }))}
                        InputLabelProps={{ shrink: true }} sx={{ minWidth: 110 }}
                    />
                    <TextField
                        label="To" type="date" size="small" value={filters.to}
                        onChange={(e) => setFilters(f => ({ ...f, to: e.target.value }))}
                        InputLabelProps={{ shrink: true }} sx={{ minWidth: 110 }}
                    />
                    <TextField
                        label="Department" select size="small" value={filters.dept}
                        onChange={(e) => setFilters(f => ({ ...f, dept: e.target.value }))}
                        sx={{ minWidth: 150 }}
                    >
                        <MenuItem value="">All</MenuItem>
                        <MenuItem value="Engineering">Engineering</MenuItem>
                        <MenuItem value="Marketing">Marketing</MenuItem>
                        <MenuItem value="Sales">Sales</MenuItem>
                        <MenuItem value="Human Resources">Human Resources</MenuItem>
                        <MenuItem value="Support">Support</MenuItem>
                        <MenuItem value="Finance">Finance</MenuItem>
                    </TextField>
                    <Button variant="contained" disabled={loading} onClick={onApply} sx={{ minWidth: 110 }}>
                        {loading ? "Loading…" : "APPLY"}
                    </Button>
                </Stack>
            </CardContent>
        </Card>
    );
}

/* ---------------- helpers ---------------- */
const num = (v, d = 0) => (v == null || v === "" || Number.isNaN(Number(v)) ? d : Number(v));
const str = (v, d = "") => (v == null ? d : String(v));
const normName = (s) => str(s).replace(/\u00A0/g, " ").replace(/\s+/g, " ").trim();

/* ---------------- Page ---------------- */
export default function Manager() {
    const [filters, setFilters] = useState({ from: "", to: "", dept: "" });
    const [applied, setApplied] = useState({ from: "", to: "", dept: "" });

    const [kpis, setKpis] = useState({ managers: 0, reviewedPeople: 0, overallAvg: null, highRate: 0 });
    const [avgByMgr, setAvgByMgr] = useState([]);   // [{manager, n, avg, sd}]
    const [bubbles, setBubbles] = useState([]);     // [{manager, team, avg, highPct}]
    const [loading, setLoading] = useState(false);
    const [err, setErr] = useState("");

    async function loadAll() {
        setLoading(true); setErr("");
        const q = { ...applied };
        try {
            const [k, a, b] = await Promise.all([
                apiGet("/api/v1/performance/manager/kpis", q),
                apiGet("/api/v1/performance/manager/avg-by-manager", q),
                apiGet("/api/v1/performance/manager/bubbles", q),
            ]);

            setKpis({
                managers: num(k.managers ?? k.total_managers),
                reviewedPeople: num(k.reviewedPeople ?? k.reviewed_people ?? k.reviewed),
                overallAvg: k.overallAvg != null ? num(k.overallAvg ?? k.avg ?? k.avg_score) : null,
                highRate: num(k.highRate ?? k.high_rate ?? k.pct_ge_8),
            });

            setAvgByMgr(Array.isArray(a) ? a.map(r => ({
                manager: normName(r.manager ?? r.manager_name ?? r.name ?? "(unknown)"),
                n: num(r.n ?? r.count ?? r.reviewed),
                avg: r.avg != null ? num(r.avg ?? r.average ?? r.avg_score) : null,
                sd: num(r.sd ?? r.stddev ?? r.stdev ?? r.sigma),
            })) : []);

            setBubbles(Array.isArray(b) ? b.map(r => ({
                manager: normName(r.manager ?? r.manager_name ?? r.name ?? "(unknown)"),
                team: num(r.team ?? r.team_size ?? r.size),
                avg: r.avg != null ? num(r.avg ?? r.avg_score ?? r.average) : null,
                highPct: num(r.highPct ?? r.high_pct ?? r.pct_ge_8),
            })) : []);

        } catch (e) {
            console.error(e);
            setErr(e.message || String(e));
            setAvgByMgr([]); setBubbles([]);
            setKpis({ managers: 0, reviewedPeople: 0, overallAvg: null, highRate: 0 });
        } finally {
            setLoading(false);
        }
    }

    useEffect(() => { loadAll(); }, [applied]);

    const highPctByManager = useMemo(() => {
        const m = Object.create(null);
        (Array.isArray(bubbles) ? bubbles : []).forEach(b => {
            m[normName(b.manager)] = Number(b.highPct ?? 0);
        });
        return m;
    }, [bubbles]);

    /* -------- Derived datasets -------- */
    const barData = useMemo(() => (
        avgByMgr.map(r => ({
            manager: r.manager,
            avg: r.avg ?? 0,
            err: [Math.min(r.sd ?? 0, (r.avg ?? 0)), Math.min(r.sd ?? 0, 10 - (r.avg ?? 0))],
        }))
    ), [avgByMgr]);

    const bubbleData = useMemo(() => (
        bubbles.map(r => ({
            x: r.team,
            y: r.avg ?? 0,
            z: Math.max(1, r.highPct), // bubble size
            label: r.manager,
        }))
    ), [bubbles]);

    // Merge views
    const managers = useMemo(() => {
        const byName = new Map();
        avgByMgr.forEach(r => {
            const k = normName(r.manager);
            byName.set(k, {
                manager: k,
                n: num(r.n),
                avg: num(r.avg ?? 0),
                sd: num(r.sd ?? 0),
                team: null,
                highPct: null,
            });
        });
        bubbles.forEach(r => {
            const k = normName(r.manager);
            const ex = byName.get(k) || { manager: k, n: 0, avg: num(r.avg ?? 0), sd: 0 };
            byName.set(k, { ...ex, team: num(r.team), highPct: num(r.highPct) });
        });
        return Array.from(byName.values()).sort((a, b) => (b.n || 0) - (a.n || 0));
    }, [avgByMgr, bubbles]);

    // ====== PIE: fixed order + side list ======
    const PIE_ORDER = [
        "Daniel Jackson",
        "James Wilson",
        "Jennifer Smith",
        "Kathleen Cox",
        "Matthew Taylor",
        "Michael Rodriguez",
        "Others",
        "Ryan White",
        "Sarah Chen",
    ];
    // Build counts for named managers; aggregate everything else as Others
    const pieData = useMemo(() => {
        const counts = new Map();
        managers.forEach(m => counts.set(m.manager, m.n || 0));

        let others = 0;
        managers.forEach(m => {
            if (!PIE_ORDER.includes(m.manager)) others += (m.n || 0);
        });

        const arr = PIE_ORDER.map(name => {
            if (name === "Others") return { name, value: others };
            return { name, value: counts.get(name) || 0 };
        });
        return arr;
    }, [managers]);

    // High-score Reviews by Manager (≥ 8.0)
    const pieHighData = useMemo(() => {
        const rows = managers.map(m => ({
            name: m.manager,
            value: Math.round((m.n || 0) * (num(m.highPct) / 100)),
        })).filter(r => r.value > 0);

        if (!rows.length) return [];
        const top = rows.sort((a, b) => b.value - a.value).slice(0, 10);
        return top;
    }, [managers]);

    // Colors per manager (consistent across pie/list/bubbles)
    const MANAGER_COLORS = {
        "Daniel Jackson": "#42a5f5",
        "James Wilson": "#7e57c2",
        "Jennifer Smith": "#26a69a",
        "Kathleen Cox": "#ff7043",
        "Matthew Taylor": "#9ccc65",
        "Michael Rodriguez": "#29b6f6",
        "Others": "#9e9e9e",
        "Ryan White": "#ab47bc",
        "Sarah Chen": "#ef5350",
    };
    const PIE_COLORS = PIE_ORDER.map(n => MANAGER_COLORS[n] || "#1976d2");

    // Colored table rows dataset (columns unchanged)
    const avgByMgrRows = useMemo(() => (
        (Array.isArray(avgByMgr) ? avgByMgr : []).map((r, i) => ({
            id: i + 1,
            manager: normName(r.manager),
            n: Number(r.n ?? 0),
            avg: r.avg != null ? Number(r.avg) : 0,
            sd: Number(r.sd ?? 0),
            highPct: highPctByManager[normName(r.manager)] ?? 0,
        }))
    ), [avgByMgr, highPctByManager]);

    /* -------- DataGrid columns (UNCHANGED) -------- */
    const columns = [
        { field: "manager", headerName: "Manager", flex: 1, minWidth: 180 },
        { field: "n", headerName: "Reviewed", width: 110, type: "number" },
        {
            field: "avg", headerName: "Avg", width: 110, type: "number",
            renderCell: (p) => {
                const v = Number(p?.value ?? 0);
                return <Chip size="small" label={v.toFixed(2)}
                    color={v >= 8 ? "success" : v >= 6 ? "primary" : "default"} />;
            }
        },
        {
            field: "sd",
            headerName: "σ",
            width: 90,
            type: "number",
            valueGetter: (params) => {
                const v = params?.row?.sd ?? params?.value ?? 0;
                return Number.isFinite(Number(v)) ? Number(v) : 0;
            },
            renderCell: (params) => <span>{Number(params?.value ?? 0).toFixed(2)}</span>,
            sortComparator: (a, b) => Number(a) - Number(b),
        },
        {
            field: "highPct", headerName: "% ≥ 8.0", width: 110, type: "number",
            renderCell: (p) => <span>{Number(p?.value ?? 0).toFixed(0)}%</span>
        },
    ];

    // Table row tint by %≥8.0 (no column changes)
    const getRowClassName = (params) => {
        const pct = Number(params?.row?.highPct ?? 0);
        if (pct >= 70) return "hi-70";
        if (pct >= 50) return "hi-50";
        if (pct >= 30) return "hi-30";
        return "";
    };

    // Bubble points with per-point color
    const bubblePoints = useMemo(() => (
        bubbleData.map(p => ({
            ...p,
            color: MANAGER_COLORS[p.label] || "#7C4DFF",
        }))
    ), [bubbleData]);

    return (
        <Container maxWidth="xl" sx={{ px: { xs: 1, sm: 2 } }}>
            {/* Top row: KPI stack + Filters (UNCHANGED) */}
            <Stack direction={{ xs: "column-reverse", md: "row" }} spacing={2} sx={{ mb: 2 }} alignItems="stretch">
                <Box sx={{ flex: "1 1 auto" }}>
                    <Card sx={{ height: 110, width: 770 }}>
                        <CardContent sx={{ py: 1.25 }}>
                            <Grid container spacing={2}>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard
                                        icon={<PeopleAltIcon />}
                                        label="Managers"
                                        value={kpis.managers}
                                        color="#1976d2"
                                    />
                                </Grid>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard
                                        icon={<AssessmentIcon />}
                                        label="Reviewed People"
                                        value={kpis.reviewedPeople}
                                        color="#26A69A"
                                    />
                                </Grid>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard
                                        icon={<TrendingUpIcon />}
                                        label="Overall Avg"
                                        value={kpis.overallAvg != null ? kpis.overallAvg.toFixed(2) : "—"}
                                        color="#7B1FA2"
                                    />
                                </Grid>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard
                                        icon={<StarRateIcon />}
                                        label="≥ 8.0 Rate"
                                        value={kpis.highRate.toFixed(0)}
                                        suffix="%"
                                        color="#FF7043"
                                    />
                                </Grid>
                            </Grid>
                        </CardContent>
                    </Card>
                </Box>

                <Box sx={{ minWidth: { md: 640 }, width: { md: 420 } }}>
                    <FiltersCard
                        filters={filters}
                        setFilters={setFilters}
                        loading={loading}
                        onApply={() => setApplied(filters)}
                    />
                    {err ? <Typography variant="caption" color="error" sx={{ mt: 1, display: "block" }}>{err}</Typography> : null}
                </Box>
            </Stack>

            {/* Charts row 1: Pie + side list (LEFT) */}
            <Grid container spacing={2} sx={{ mb: 2 }}>
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 430, width:540 }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>
                                Share of Reviews by Manager
                            </Typography>
                            <Stack direction="row" spacing={2} sx={{ height: "85%" }}>
                                <Box sx={{ flex: "0 0 58%" }}>
                                    <ResponsiveContainer width="100%" height="100%">
                                        <PieChart>
                                            <Pie
                                                data={pieData}
                                                dataKey="value"
                                                nameKey="name"
                                                innerRadius={70}
                                                outerRadius={100}
                                                paddingAngle={3}
                                                isAnimationActive={false}
                                                label={({ percent }) => `${(percent * 100).toFixed(0)}%`}
                                            >
                                                {pieData.map((entry, i) => (
                                                    <Cell key={entry.name} fill={PIE_COLORS[i % PIE_COLORS.length]} />
                                                ))}
                                            </Pie>
                                            <RechartsTooltip formatter={(v, n) => [v, n]} />
                                        </PieChart>
                                    </ResponsiveContainer>
                                </Box>
                                <Box sx={{ flex: "1 1 auto", display: "flex", flexDirection: "column", gap: 1, overflowY: "auto" }}>
                                    {PIE_ORDER.map((name) => {
                                        const d = pieData.find(x => x.name === name) || { value: 0 };
                                        const color = MANAGER_COLORS[name] || "#1976d2";
                                        return (
                                            <Stack key={name} direction="row" spacing={1} alignItems="center">
                                                <Box sx={{ width: 12, height: 12, borderRadius: 0.75, bgcolor: color }} />
                                                <Typography variant="body2" sx={{ flex: 1 }}>{name}</Typography>
                                                <Chip size="small" label={d.value} sx={{ bgcolor: `${color}1A` }} />
                                            </Stack>
                                        );
                                    })}
                                </Box>
                            </Stack>
                            {!pieData.length && <Typography variant="body2" color="text.secondary">No data</Typography>}
                        </CardContent>
                    </Card>
                </Grid>

                {/* Middle: Team Size vs Avg Score (bubble = % ≥ 8.0) */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 430, width: 410, bgcolor: "#f7fdf9" }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>
                                Team Size vs Avg Score (bubble = % ≥ 8.0)
                            </Typography>
                            <Box sx={{ width: "100%", height: "85%" }}>
                                <ResponsiveContainer width="100%" height="100%">
                                    <ScatterChart margin={{ top: 12, right: 16, left: 0, bottom: 24 }}>
                                        <CartesianGrid strokeDasharray="3 3" />
                                        <XAxis type="number" dataKey="x" name="Team size" />
                                        <YAxis type="number" dataKey="y" name="Avg score" domain={[0, 10]} />
                                        <ZAxis type="number" dataKey="z" range={[60, 380]} name="% ≥ 8.0" unit="%" />
                                        <RechartsTooltip
                                            cursor={{ strokeDasharray: "3 3" }}
                                            formatter={(val, name) => {
                                                if (name === "x") return [val, "Team size"];
                                                if (name === "y") return [Number(val).toFixed(2), "Avg score"];
                                                if (name === "z") return [Number(val).toFixed(0) + "%", "% ≥ 8.0"];
                                                return [val, name];
                                            }}
                                            labelFormatter={(_, payload) => (payload?.[0]?.payload?.label || "")}
                                        />
                                        <Legend verticalAlign="bottom" />
                                        <Scatter name="Managers" data={bubblePoints}>
                                            {bubblePoints.map((p, i) => (
                                                <Cell key={`${p.label}-${i}`} fill={p.color} />
                                            ))}
                                        </Scatter>
                                    </ScatterChart>
                                </ResponsiveContainer>
                            </Box>
                            {!bubblePoints.length && <Typography variant="body2" color="text.secondary">No data</Typography>}
                        </CardContent>
                    </Card>
                </Grid>

                {/* Right: High-score Reviews by Manager (≥ 8.0) */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 430, width: 420 }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>
                                High-score Reviews by Manager (≥ 8.0)
                            </Typography>
                            <Box sx={{ width: "100%", height: "85%" }}>
                                <ResponsiveContainer width="100%" height="100%">
                                    <BarChart
                                        layout="vertical"
                                        data={pieHighData}
                                        margin={{ top: 12, right: 24, left: 80, bottom: 12 }}
                                    >
                                        <CartesianGrid strokeDasharray="3 3" />
                                        <XAxis type="number" allowDecimals={false} />
                                        <YAxis dataKey="name" type="category" width={1} tick={{ fontSize: 12 }} />
                                        <RechartsTooltip formatter={(v) => [v, "High-score reviews"]} />
                                        <Legend />
                                        <Bar dataKey="value" name="High-score reviews" fill="#7C4DFF" radius={[0, 4, 4, 0]} barSize={18} />
                                    </BarChart>
                                </ResponsiveContainer>
                            </Box>
                            {!pieHighData.length && <Typography variant="body2" color="text.secondary">No data</Typography>}
                        </CardContent>
                    </Card>
                </Grid>
            </Grid>

            {/* Row 2: Table + Avg Score by Manager (σ) */}
            <Grid container spacing={2}>
                <Grid item xs={12} md={8}>
                    <Card sx={{ height: 520, width: 800 }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>Managers</Typography>
                            <div style={{ height: 440, width: "100%" }}>
                                <DataGrid
                                    rows={avgByMgrRows}
                                    columns={columns}
                                    getRowId={(row) => row.id}
                                    disableRowSelectionOnClick
                                    pageSizeOptions={[5, 10, 25]}
                                    initialState={{ pagination: { paginationModel: { pageSize: 10 } } }}
                                    getRowClassName={getRowClassName}
                                    sx={{
                                        "& .MuiDataGrid-row:nth-of-type(odd)": { bgcolor: "rgba(0,0,0,0.025)" },
                                        "& .hi-30": { bgcolor: "rgba(25,118,210,0.06)" },
                                        "& .hi-50": { bgcolor: "rgba(76,175,80,0.08)" },
                                        "& .hi-70": { bgcolor: "rgba(255,193,7,0.10)" },
                                    }}
                                />
                            </div>
                        </CardContent>
                    </Card>
                </Grid>

                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 520, width: 590 }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>
                                Avg Score by Manager (σ as error bars)
                            </Typography>
                            <Box sx={{ width: "100%", height: "100%" }}>
                                <ResponsiveContainer width="100%" height="100%">
                                    <BarChart data={barData} margin={{ top: 12, right: 16, left: 0, bottom: 48 }}>
                                        <CartesianGrid strokeDasharray="3 3" />
                                        <XAxis dataKey="manager" interval={0} angle={-30} textAnchor="end" height={60} />
                                        <YAxis domain={[0, 10]} />
                                        <RechartsTooltip formatter={(v, n) => [n === "avg" ? Number(v).toFixed(2) : v, n]} />
                                        <Bar dataKey="avg" fill="#1976d2" radius={[4, 4, 0, 0]}>
                                            <ErrorBar dataKey="err" direction="y" width={3} stroke="#555" />
                                        </Bar>
                                    </BarChart>
                                </ResponsiveContainer>
                            </Box>
                            {!barData.length && <Typography variant="body2" color="text.secondary">No data</Typography>}
                        </CardContent>
                    </Card>
                </Grid>
            </Grid>
        </Container>
    );
}
