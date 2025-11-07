/* eslint-disable react-hooks/exhaustive-deps */
import React, { useEffect, useState } from "react";
import axios from "axios";
import {
    Container, Card, CardContent, Typography, Box, Grid, Stack,
    TextField, MenuItem, Button, Chip
} from "@mui/material";
import {
    ResponsiveContainer, BarChart, Bar, CartesianGrid, XAxis, YAxis,
    Tooltip as RechartsTooltip, LineChart, Line, Legend
} from "recharts";
import { DataGrid, GridToolbar } from "@mui/x-data-grid";
import AssessmentIcon from "@mui/icons-material/Assessment";
import PeopleAltIcon from "@mui/icons-material/PeopleAlt";
import TrendingUpIcon from "@mui/icons-material/TrendingUp";
import SyncAltIcon from "@mui/icons-material/SyncAlt";

/* ---------- Config ---------- */
const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const http = axios.create({ baseURL: API, withCredentials: true });

/* ---------- Helpers ---------- */
const num = (v, d = 0) => (v == null || v === "" || Number.isNaN(Number(v)) ? d : Number(v));

/* ---------- KPI Card ---------- */
function KPICard({ icon, label, value, color = "#1976d2" }) {
    return (
        <Card sx={{
            height: 90, borderLeft: `5px solid ${color}`, bgcolor: `${color}10`,
            transition: "0.25s", "&:hover": { boxShadow: 6, transform: "translateY(-1px)" }
        }}>
            <CardContent sx={{ py: 1.25 }}>
                <Stack direction="row" spacing={1.75} alignItems="center">
                    <Box sx={{ "& svg": { fontSize: 28 }, color }}>{icon}</Box>
                    <Box>
                        <Typography variant="overline" color="text.secondary">{label}</Typography>
                        <Typography variant="h6" sx={{ lineHeight: 1.1 }}>
                            {value ?? "—"}
                        </Typography>
                    </Box>
                </Stack>
            </CardContent>
        </Card>
    );
}

/* ---------- Filters ---------- */
function FiltersCard({ filters, setFilters, onApply, loading }) {
    return (
        <Card sx={{ height: 110 }}>
            <CardContent sx={{ py: 1.25 }}>
                <Stack direction={{ xs: "column", sm: "row" }} spacing={1.5} alignItems="center">
                    <TextField
                        label="From" type="date" size="small" value={filters.from}
                        onChange={(e) => setFilters((f) => ({ ...f, from: e.target.value }))}
                        InputLabelProps={{ shrink: true }} sx={{ minWidth: 110 }}
                    />
                    <TextField
                        label="To" type="date" size="small" value={filters.to}
                        onChange={(e) => setFilters((f) => ({ ...f, to: e.target.value }))}
                        InputLabelProps={{ shrink: true }} sx={{ minWidth: 110 }}
                    />
                    <TextField
                        label="Department" select size="small" value={filters.dept}
                        onChange={(e) => setFilters((f) => ({ ...f, dept: e.target.value }))}
                        sx={{ minWidth: 150 }}
                    >
                        <MenuItem value="">All</MenuItem>
                        <MenuItem value="Engineering">Engineering</MenuItem>
                        <MenuItem value="Sales">Sales</MenuItem>
                        <MenuItem value="Marketing">Marketing</MenuItem>
                        <MenuItem value="Support">Support</MenuItem>
                        <MenuItem value="Finance">Finance</MenuItem>
                    </TextField>
                    <Button variant="contained" onClick={onApply} disabled={loading} sx={{ minWidth: 110 }}>
                        {loading ? "Loading…" : "APPLY"}
                    </Button>
                </Stack>
            </CardContent>
        </Card>
    );
}

/* ---------- Main Component ---------- */
export default function Alignment() {
    const [filters, setFilters] = useState({ from: "", to: "", dept: "" });
    const [applied, setApplied] = useState({ from: "", to: "", dept: "" });
    const [loading, setLoading] = useState(false);
    const [err, setErr] = useState("");

    const [kpis, setKpis] = useState({ totalEmployees: 0, avgAlignment: 0, alignedCount: 0, departments: 0 });
    const [distData, setDistData] = useState([]);   // left chart
    const [trendData, setTrendData] = useState([]); // middle chart
    const [topGaps, setTopGaps] = useState([]);     // right chart
    const [rows, setRows] = useState([]);

    const gapColor = (v) => {
        if (!Number.isFinite(v)) return "default";
        const a = Math.abs(v);
        if (a <= 0.5) return "success";
        if (a <= 1.0) return "primary";
        if (a <= 1.5) return "warning";
        return "error";
    };

    const columns = [
        { field: "employee", headerName: "Employee", flex: 1, minWidth: 160 },
        { field: "role", headerName: "Role", flex: 1, minWidth: 140 },
        { field: "manager", headerName: "Manager", flex: 1, minWidth: 140 },
        { field: "department", headerName: "Department", width: 160 },

        {
            field: "selfScore",
            headerName: "Self Rating",
            width: 120,
            sortable: true,
            // IMPORTANT: read from p.value (the field), not row.selfScore
            renderCell: (p) => (
                <Chip
                    size="small"
                    label={Number.isFinite(p.value) ? (Math.round(p.value * 10) / 10) : "—"}
                    color="primary"
                    variant="outlined"
                />
            ),
            // Keep numeric sort stable
            sortComparator: (a, b) =>
                (Number.isFinite(a) ? a : -Infinity) - (Number.isFinite(b) ? b : -Infinity),
        },

        {
            field: "managerScore",
            headerName: "Manager Rating",
            width: 140,
            sortable: true,
            renderCell: (p) => (
                <Chip
                    size="small"
                    label={Number.isFinite(p.value) ? (Math.round(p.value * 10) / 10) : "—"}
                    color="secondary"
                    variant="outlined"
                />
            ),
            sortComparator: (a, b) =>
                (Number.isFinite(a) ? a : -Infinity) - (Number.isFinite(b) ? b : -Infinity),
        },

        {
            field: "alignmentGap",
            headerName: "Gap (Δ)",
            width: 110,
            sortable: true,
            renderCell: (p) => {
                const v = Number.isFinite(p.value) ? p.value : null;
                const label = v == null ? "—" : (v > 0 ? `+${v.toFixed(2)}` : v.toFixed(2));
                const a = v == null ? null : Math.abs(v);
                const color =
                    v == null ? "default" :
                        a <= 0.5 ? "success" :
                            a <= 1.0 ? "primary" :
                                a <= 1.5 ? "warning" : "error";
                return <Chip size="small" label={label} color={color} />;
            },
            sortComparator: (a, b) =>
                (Number.isFinite(a) ? a : -Infinity) - (Number.isFinite(b) ? b : -Infinity),
        },
        { field: "lastReview", headerName: "Last Review", width: 130 },
    ];
    const bucketOf = (g) => {
        if (g < 0.5) return "0–0.5";
        if (g < 1.0) return "0.5–1.0";
        if (g < 1.5) return "1.0–1.5";
        if (g < 2.0) return "1.5–2.0";
        return "≥ 2.0";
    };
    useEffect(() => {
        const fetchData = async () => {
            try {
                setLoading(true);
                setErr("");

                const params = {};
                if (applied.from) params.from = applied.from;
                if (applied.to) params.to = applied.to;
                if (applied.dept) params.dept = applied.dept; // backend expects "dept"

                const token = localStorage.getItem("access_token");
                const headers = token ? { Authorization: `Bearer ${token}` } : {};

                const { data } = await http.get("/api/v1/performance/alignment", { params, headers });

                const items = Array.isArray(data) ? data : [];

                // Table
                const rowsMapped = items.map((r, i) => ({
                    id: r.employee_id ?? i + 1,
                    employee: r.employee ?? "—",
                    role: r.role ?? "",
                    manager: r.manager ?? "",
                    department: r.department ?? "—",
                    selfScore: r.self_rating != null ? Number(r.self_rating) : null,
                    managerScore: r.manager_rating != null ? Number(r.manager_rating) : null,
                    alignmentGap: r.delta != null ? Number(r.delta) : null,
                    lastReview: r.lastReview || r.review_date || "",
                }));
                setRows(rowsMapped);

                // KPIs
                const totalEmployees = rowsMapped.length;
                const gapsAbs = rowsMapped
                    .map((r) => (typeof r.alignmentGap === "number" ? Math.abs(r.alignmentGap) : null))
                    .filter((x) => x != null);
                const avgAlignment = gapsAbs.length ? gapsAbs.reduce((a, b) => a + b, 0) / gapsAbs.length : 0;
                const alignedCount = gapsAbs.filter((g) => g <= 1).length;
                const departments = new Set(rowsMapped.map((r) => r.department || "—")).size;
                setKpis({ totalEmployees, avgAlignment, alignedCount, departments });

                // Left: Distribution (Aligned/Misaligned by abs gap)
                const makeBucket = (g) => {
                    if (g < 0.5) return "0–0.5";
                    if (g < 1.0) return "0.5–1.0";
                    if (g < 1.5) return "1.0–1.5";
                    if (g < 2.0) return "1.5–2.0";
                    return "≥ 2.0";
                };
                const order = ["0–0.5", "0.5–1.0", "1.0–1.5", "1.5–2.0", "≥ 2.0"];
                const bucketMap = new Map(order.map((b) => [b, { bucket: b, aligned: 0, misaligned: 0 }]));
                gapsAbs.forEach((g) => {
                    const b = makeBucket(g);
                    const rec = bucketMap.get(b);
                    if (!rec) return;
                    if (g <= 1) rec.aligned += 1; else rec.misaligned += 1;
                });
                setDistData(order.map((b) => bucketMap.get(b)));

                // Middle: Trend (per month)
                const monthKey = (d) => {
                    if (!d) return "—";
                    const t = new Date(d);
                    if (isNaN(t)) return "—";
                    return `${t.getFullYear()}-${String(t.getMonth() + 1).padStart(2, "0")}`;
                };
                const monthMap = new Map(); // { selfSum, manSum, gapSum, n }
                items.forEach((r) => {
                    const m = monthKey(r.review_date);
                    if (m === "—") return;
                    const self = Number(r.self_rating);
                    const man = Number(r.manager_rating);
                    const gap = Math.abs(Number(r.delta));
                    if (!Number.isFinite(self) || !Number.isFinite(man) || !Number.isFinite(gap)) return;
                    const acc = monthMap.get(m) || { selfSum: 0, manSum: 0, gapSum: 0, n: 0 };
                    acc.selfSum += self; acc.manSum += man; acc.gapSum += gap; acc.n += 1;
                    monthMap.set(m, acc);
                });
                const trend = Array.from(monthMap.entries())
                    .sort((a, b) => (a[0] < b[0] ? -1 : 1))
                    .map(([month, v]) => ({
                        month,
                        self: +(v.selfSum / v.n).toFixed(2),
                        manager: +(v.manSum / v.n).toFixed(2),
                        gap: +(v.gapSum / v.n).toFixed(2),
                    }));
                setTrendData(trend);

                // Right: Top misalignments (|Δ|)
                const top = [...rowsMapped]
                    .filter((r) => Number.isFinite(r.alignmentGap))
                    .sort((a, b) => Math.abs(b.alignmentGap) - Math.abs(a.alignmentGap))
                    .slice(0, 10)
                    .map((r) => ({ employee: r.employee, gap: +Math.abs(r.alignmentGap).toFixed(2) }));
                setTopGaps(top);
            } catch (e) {
                console.error(e);
                setErr(e?.response?.data?.detail ? String(e.response.data.detail) : "Failed to load alignment data.");
                setRows([]);
                setKpis({ totalEmployees: 0, avgAlignment: 0, alignedCount: 0, departments: 0 });
                setDistData([]); setTrendData([]); setTopGaps([]);
            } finally {
                setLoading(false);
            }
        };

        fetchData();
    }, [applied]);

    return (
        <Container maxWidth="xl" sx={{ px: { xs: 1, sm: 1.2 } }}>
            {/* KPI Cards + Filters */}
            <Stack direction={{ xs: "column-reverse", md: "row" }} spacing={2} sx={{ mb: 2 }} alignItems="stretch">
                <Box sx={{ flex: "1 1 auto" }}>
                    <Card sx={{ height: 110, width: 800 }}>
                        <CardContent sx={{ py: 1 }}>
                            <Grid container spacing={2}>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard icon={<PeopleAltIcon />} label="TOTAL EMPLOYEES" value={kpis.totalEmployees} color="#1976d2" />
                                </Grid>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard icon={<TrendingUpIcon />} label="AVG ALIGNMENT" value={kpis.avgAlignment ? kpis.avgAlignment.toFixed(2) : "—"} color="#26A69A" />
                                </Grid>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard icon={<SyncAltIcon />} label="ALIGNED" value={kpis.alignedCount} color="#7C4DFF" />
                                </Grid>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard icon={<AssessmentIcon />} label="DEPARTMENTS" value={kpis.departments} color="#FF7043" />
                                </Grid>
                            </Grid>
                        </CardContent>
                    </Card>
                </Box>

                <Box sx={{ minWidth: { md: 640 }, width: { md: 400 } }}>
                    <FiltersCard
                        filters={filters}
                        setFilters={setFilters}
                        loading={loading}
                        onApply={() => setApplied(filters)}
                    />
                    {err && <Typography variant="caption" color="error">{err}</Typography>}
                </Box>
            </Stack>

            {/* Charts Row: Left · Middle · Right */}
            <Grid container spacing={2} sx={{ mb: 2 }}>
                {/* Left: Alignment Distribution */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 420, width: 450 }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>Alignment Distribution</Typography>
                            <ResponsiveContainer width="100%" height="85%">
                                <BarChart data={distData}>
                                    <CartesianGrid strokeDasharray="3 3" />
                                    <XAxis dataKey="bucket" />
                                    <YAxis allowDecimals={false} />
                                    <RechartsTooltip />
                                    <Legend />
                                    <Bar dataKey="aligned" fill="#26A69A" name="Aligned" radius={[4, 4, 0, 0]} />
                                    <Bar dataKey="misaligned" fill="#d32f2f" name="Misaligned" radius={[4, 4, 0, 0]} />
                                </BarChart>
                            </ResponsiveContainer>
                            {!distData.length && <Typography variant="body2" color="text.secondary">No data</Typography>}
                        </CardContent>
                    </Card>
                </Grid>

                {/* Middle: Self vs Manager Alignment Trend */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 420, width: 465 }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>Self vs Manager Alignment Trend</Typography>
                            <ResponsiveContainer width="100%" height="85%">
                                <LineChart data={trendData}>
                                    <CartesianGrid strokeDasharray="3 3" />
                                    <XAxis dataKey="month" />
                                    <YAxis domain={[0, 10]} />
                                    <RechartsTooltip />
                                    <Legend />
                                    <Line type="monotone" dataKey="self" stroke="#1976d2" strokeWidth={2} dot />
                                    <Line type="monotone" dataKey="manager" stroke="#FF7043" strokeWidth={2} dot />
                                    <Line type="monotone" dataKey="gap" stroke="#7C4DFF" strokeWidth={2} dot />
                                </LineChart>
                            </ResponsiveContainer>
                            {!trendData.length && <Typography variant="body2" color="text.secondary">No data</Typography>}
                        </CardContent>
                    </Card>
                </Grid>

                {/* Right: Top Misalignments */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 420, width: 465 }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>Top Misalignments (|Δ|)</Typography>
                            <ResponsiveContainer width="100%" height="85%">
                                <BarChart data={topGaps} layout="vertical" margin={{ top: 8, right: 16, left: 16, bottom: 8 }}>
                                    <CartesianGrid strokeDasharray="3 3" />
                                    <XAxis type="number" domain={[0, "dataMax"]} />
                                    <YAxis type="category" dataKey="employee" width={120} />
                                    <RechartsTooltip />
                                    <Bar dataKey="gap" fill="#ef5350" radius={[0, 4, 4, 0]} />
                                </BarChart>
                            </ResponsiveContainer>
                            {!topGaps.length && <Typography variant="body2" color="text.secondary">No data</Typography>}
                        </CardContent>
                    </Card>
                </Grid>
            </Grid>

            {/* Table */}
            <Grid container spacing={2}>
                <Grid item xs={12}>
                    <Card sx={{ height: 600, width: 1430 }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>Self vs Manager Alignment</Typography>
                            <Box sx={{ height: 540, width: "100%" }}>
                                <DataGrid
                                    rows={rows}
                                    columns={columns}
                                    disableRowSelectionOnClick
                                    getRowId={(r) => r.id}
                                    loading={loading}
                                    pageSizeOptions={[10, 20, 50]}
                                    initialState={{
                                        pagination: { paginationModel: { pageSize: 10 } },
                                        sorting: { sortModel: [{ field: "employee", sort: "asc" }] },
                                    }}
                                    slots={{ toolbar: GridToolbar }}
                                    slotProps={{ toolbar: { showQuickFilter: true, quickFilterProps: { debounceMs: 300 } } }}
                                    density="comfortable"
                                />
                            </Box>
                            {!rows.length && !loading && <Typography variant="body2" color="text.secondary">No data</Typography>}
                        </CardContent>
                    </Card>
                </Grid>
            </Grid>
        </Container>
    );
}
