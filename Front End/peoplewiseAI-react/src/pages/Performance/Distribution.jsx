/* eslint-disable react-hooks/exhaustive-deps */
import React, { useEffect, useMemo, useState } from "react";
import {
    Box, Button, Card, CardContent, Chip, Container, Grid, MenuItem,
    Stack, TextField, Typography
} from "@mui/material";
import { DataGrid } from "@mui/x-data-grid";
import AssessmentIcon from "@mui/icons-material/Assessment";
import TrendingUpIcon from "@mui/icons-material/TrendingUp";
import StarRateIcon from "@mui/icons-material/StarRate";
import ApartmentIcon from "@mui/icons-material/Apartment";
import {
    ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid,
    Tooltip as RechartsTooltip, PieChart, Pie, Cell, LineChart, Line
} from "recharts";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

/* ---------------- API helper (unchanged) ---------------- */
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
    if (!res.ok) throw new Error((json && (json.detail || json.message || json.error?.message)) || `${res.status} ${res.statusText}`);
    return json;
}
const coalesceArray = (x) => {
    if (Array.isArray(x)) return x;
    if (x && Array.isArray(x.items)) return x.items;
    if (x && x.data && Array.isArray(x.data)) return x.data;
    if (x && x.results && Array.isArray(x.results)) return x.results;
    return [];
};
const getErrorMessage = (e) => {
    if (!e) return "Unknown error";
    if (typeof e === "string") return e;
    if (e.message) return String(e.message);
    try { return JSON.stringify(e); } catch { return String(e); }
};

/* ---------------- tiny utils ---------------- */
const num = (v, d = 0) => (v == null || v === "" || Number.isNaN(Number(v)) ? d : Number(v));
const str = (v, d = "") => (v == null ? d : String(v));

/* ---- Your existing colored KPI card (unchanged) ---- */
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
                            {value ?? "—"}{suffix || ""}
                        </Typography>
                    </Box>
                </Stack>
            </CardContent>
        </Card>
    );
}

/* ---- Filters (unchanged) ---- */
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
                    <Button variant="contained" disabled={loading} onClick={onApply} sx={{ minWidth: 100 }}>
                        {loading ? "Loading…" : "APPLY"}
                    </Button>
                </Stack>
            </CardContent>
        </Card>
    );
}

/* ---------------- Page ---------------- */
export default function Distribution() {
    const [filters, setFilters] = useState({ from: "", to: "", dept: "" });
    const [applied, setApplied] = useState({ from: "", to: "", dept: "" });

    // KPIs
    const [employeesReviewed, setEmployeesReviewed] = useState(0);
    const [avgScore, setAvgScore] = useState(null);
    const [highRate, setHighRate] = useState(0);
    const [deptCount, setDeptCount] = useState(0);

    // Charts + table
    const [dist, setDist] = useState([]);      // [{bucket, count}]
    const [reviews, setReviews] = useState([]); // for table (includes department from /reviews)

    const [loading, setLoading] = useState(false);
    const [err, setErr] = useState("");

    async function loadAll(q, isCancelled) {
        setLoading(true);
        setErr("");

        const [sumRes, distRes, revRes] = await Promise.allSettled([
            apiGet("/api/v1/performance/summary", q),
            apiGet("/api/v1/performance/distribution", q),
            apiGet("/api/v1/performance/reviews", { ...q, page: 1, size: 200 }),
        ]);

        if (isCancelled()) return;

        // --- Summary KPIs ---
        if (sumRes.status === "fulfilled") {
            const s = sumRes.value || {};
            setEmployeesReviewed(num(s.employeesReviewed));
            setAvgScore(s.avgScore != null ? num(s.avgScore) : null);
        } else {
            setErr(prev => prev || getErrorMessage(sumRes.reason));
        }

        // --- Distribution (also derive ≥8% from here) ---
        if (distRes.status === "fulfilled") {
            const buckets = distRes.value;
            const clean = coalesceArray(buckets).map(b => ({
                bucket: str(b.bucket),
                count: num(b.count),
            }));
            setDist(clean);

            const total = clean.reduce((s, r) => s + r.count, 0);
            const ge8 = clean
                .filter(r => r.bucket === "8.0-8.9" || r.bucket === "9.0-10.0")
                .reduce((s, r) => s + r.count, 0);
            setHighRate(total ? Math.round((ge8 / total) * 100) : 0);
        } else {
            setErr(prev => prev || getErrorMessage(distRes.reason));
            setDist([]);
            setHighRate(0);
        }

        // --- Reviews (table + department count only) ---
        if (revRes.status === "fulfilled") {
            const items = coalesceArray(revRes.value);
            const rows = items.map((r, i) => ({
                id: r.id ?? i + 1,
                employee: str(r.employee || `${r.first_name ?? ""} ${r.last_name ?? ""}`.trim()),
                manager: str(r.manager || r.manager_name || ""),
                department: str(r.department || r.dept || r.department_name || "—"),
                role: str(r.role || r.job_title || ""),
                score:
                    r.score != null ? num(r.score)
                        : (r.manager_rating != null ? num(r.manager_rating) : null),
                lastReview: r.lastReview || r.review_date || "",
            }));
            setReviews(rows);

            const dset = new Set(rows.map(x => x.department || "—"));
            setDeptCount(dset.size);
        } else {
            setErr(prev => prev || getErrorMessage(revRes.reason));
            setReviews([]);
            setDeptCount(0);
        }

        if (!isCancelled()) setLoading(false);
    }

    useEffect(() => {
        let cancelled = false;
        const isCancelled = () => cancelled;
        loadAll({ ...applied }, isCancelled);
        return () => { cancelled = true; };
    }, [applied]);

    /* -------- Derived data for charts -------- */
    const orderedBuckets = ["<6.0", "6.0-6.9", "7.0-7.9", "8.0-8.9", "9.0-10.0"];
    const BUCKET_COLORS = {
        "<6.0": "#ef5350",
        "6.0-6.9": "#ffa726",
        "7.0-7.9": "#26a69a",
        "8.0-8.9": "#42a5f5",
        "9.0-10.0": "#7e57c2",
    };

    const histoData = useMemo(() => {
        const map = new Map(dist.map(d => [d.bucket, d.count]));
        return orderedBuckets.map(b => ({ bucket: b, count: num(map.get(b) || 0) }));
    }, [dist]);

    const pieData = useMemo(() => histoData
        .filter(d => d.count > 0)
        .map(d => ({ name: d.bucket, value: d.count })), [histoData]);

    const trendFromDist = useMemo(() => {
        const total = histoData.reduce((s, r) => s + r.count, 0) || 1;
        let cum = 0;
        return histoData.map(r => {
            cum += r.count;
            return { label: r.bucket, pct: +(cum * 100 / total).toFixed(2) };
        });
    }, [histoData]);

    const PIE_COLORS = ["#42a5f5", "#7e57c2", "#26a69a", "#ffa726", "#ef5350"];

    /* -------- Table columns (unchanged structure) -------- */
    const columns = [
        { field: "employee", headerName: "Employee", flex: 1, minWidth: 170 },
        { field: "role", headerName: "Role", flex: 1, minWidth: 140 },
        { field: "manager", headerName: "Manager", flex: 1, minWidth: 160 },
        { field: "department", headerName: "Department", width: 170 },
        {
            field: "score", headerName: "Score", width: 110,
            renderCell: (p) => {
                const v = num(p.value);
                return <Chip size="small" label={Number.isFinite(v) ? v.toFixed(2) : "—"} color={v >= 8 ? "success" : v >= 6 ? "primary" : "default"} />;
            },
        },
        { field: "lastReview", headerName: "Last Review", width: 130 },
    ];

    // color the Department cells without changing the columns definition
    const getCellClassName = (params) => {
        if (params.field !== "department") return "";
        const slug = String(params.value || "Other")
            .toLowerCase()
            .replace(/[^a-z0-9]+/g, "-");
        return `dep-${slug}`;
    };

    return (
        <Container maxWidth="xl" sx={{ px: { xs: 1, sm: 2 } }}>
            {/* KPIs + Filters (unchanged) */}
            <Stack direction={{ xs: "column-reverse", md: "row" }} spacing={2} sx={{ mb: 2 }} alignItems="stretch">
                <Box sx={{ flex: "1 1 auto" }}>
                    <Card sx={{ height: 110, width: 800 }}>
                        <Grid container spacing={2} sx={{ p: 1.25 }}>
                            <Grid item xs={12} sm={6} md={3}>
                                <KPICard
                                    icon={<AssessmentIcon />}
                                    label="EMPLOYEES REVIEWED"
                                    value={employeesReviewed}
                                    color="#1976d2"
                                />
                            </Grid>
                            <Grid item xs={12} sm={6} md={3}>
                                <KPICard
                                    icon={<TrendingUpIcon />}
                                    label="AVG SCORE"
                                    value={avgScore != null ? avgScore.toFixed(2) : "—"}
                                    color="#26A69A"
                                />
                            </Grid>
                            <Grid item xs={12} sm={6} md={3}>
                                <KPICard
                                    icon={<StarRateIcon />}
                                    label="≥ 8.0 RATE"
                                    value={highRate}
                                    suffix="%"
                                    color="#7B1FA2"
                                />
                            </Grid>
                            <Grid item xs={12} sm={6} md={3}>
                                <KPICard
                                    icon={<ApartmentIcon />}
                                    label="DEPARTMENTS"
                                    value={deptCount}
                                    color="#FF7043"
                                />
                            </Grid>
                        </Grid>
                    </Card>
                </Box>

                <Box sx={{ minWidth: { md: 600 }, width: { md: 320 } }}>
                    <FiltersCard
                        filters={filters}
                        setFilters={setFilters}
                        loading={loading}
                        onApply={() => setApplied(filters)}
                    />
                    {err ? (
                        <Typography variant="caption" color="error" sx={{ mt: 1, display: "block" }}>
                            {err}
                        </Typography>
                    ) : null}
                </Box>
            </Stack>

            {/* Charts row (LEFT: cumulative, MIDDLE: pie, RIGHT: histogram) */}
            <Grid container spacing={2} sx={{ mb: 2 }}>
                {/* LEFT: Cumulative Share */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 360, width: 460, bgcolor: "#f7fdf9" }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>Cumulative Share (Derived)</Typography>
                            <Box sx={{ width: "100%", height: "85%" }}>
                                <ResponsiveContainer width="100%" height="100%">
                                    <LineChart data={trendFromDist}>
                                        <CartesianGrid strokeDasharray="3 3" />
                                        <XAxis dataKey="label" />
                                        <YAxis domain={[0, 100]} />
                                        <RechartsTooltip />
                                        <Line
                                            type="monotone"
                                            dataKey="pct"
                                            stroke="#26a69a"
                                            strokeWidth={3}
                                            dot={{ r: 4 }}
                                            activeDot={{ r: 6 }}
                                            isAnimationActive={false}
                                        />
                                    </LineChart>
                                </ResponsiveContainer>
                            </Box>
                        </CardContent>
                    </Card>
                </Grid>

                {/* MIDDLE: Share by Rating Bucket (Pie) */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 360, width: 450, bgcolor: "#f7fdf9" }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>Share by Rating Bucket</Typography>
                            <Box sx={{ width: "100%", height: "85%" }}>
                                <ResponsiveContainer width="100%" height="100%">
                                    <PieChart>
                                        <Pie
                                            data={pieData}
                                            dataKey="value"
                                            nameKey="name"
                                            innerRadius={60}
                                            outerRadius={95}
                                            paddingAngle={3}
                                            isAnimationActive={false}
                                            label={({ name, percent }) => `${name} ${(percent * 100).toFixed(0)}%`}
                                        >
                                            {pieData.map((e, i) => (
                                                <Cell key={e.name} fill={PIE_COLORS[i % PIE_COLORS.length]} />
                                            ))}
                                        </Pie>
                                        <RechartsTooltip />
                                    </PieChart>
                                </ResponsiveContainer>
                            </Box>
                        </CardContent>
                    </Card>
                </Grid>

                {/* RIGHT: Histogram (multi-color) */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 360, width: 460 }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>Rating Distribution (Histogram)</Typography>
                            <Box sx={{ width: "100%", height: "85%" }}>
                                <ResponsiveContainer width="100%" height="100%">
                                    <BarChart data={histoData}>
                                        <CartesianGrid strokeDasharray="3 3" />
                                        <XAxis dataKey="bucket" />
                                        <YAxis allowDecimals={false} />
                                        <RechartsTooltip />
                                        <Bar dataKey="count" radius={[6, 6, 0, 0]}>
                                            {histoData.map((d, i) => (
                                                <Cell key={d.bucket} fill={BUCKET_COLORS[d.bucket] || "#1976d2"} />
                                            ))}
                                        </Bar>
                                    </BarChart>
                                </ResponsiveContainer>
                            </Box>
                        </CardContent>
                    </Card>
                </Grid>
            </Grid>

            {/* Table */}
            <Card>
                <CardContent>
                    <Typography variant="subtitle1" sx={{ mb: 1 }}>Latest Reviews (with Department)</Typography>
                    <div style={{ height: 520, width: "100%" }}>
                        <DataGrid
                            rows={reviews}
                            columns={columns}
                            getRowId={(r) => r.id}
                            disableRowSelectionOnClick
                            loading={loading}
                            pageSizeOptions={[10, 20, 50]}
                            initialState={{ pagination: { paginationModel: { pageSize: 20 } } }}
                            density="comfortable"
                            getCellClassName={getCellClassName}
                            sx={{
                                // subtle zebra for readability
                                "& .MuiDataGrid-row:nth-of-type(odd)": {
                                    bgcolor: "rgba(0,0,0,0.02)",
                                },
                                // Department color tints
                                "& .dep-engineering": { bgcolor: "rgba(25,118,210,0.10)", borderRadius: 1 },
                                "& .dep-marketing": { bgcolor: "rgba(255,112,67,0.12)", borderRadius: 1 },
                                "& .dep-sales": { bgcolor: "rgba(124,77,255,0.12)", borderRadius: 1 },
                                "& .dep-human-resources": { bgcolor: "rgba(156,204,101,0.18)", borderRadius: 1 },
                                "& .dep-support": { bgcolor: "rgba(38,198,218,0.14)", borderRadius: 1 },
                                "& .dep-finance": { bgcolor: "rgba(233,30,99,0.10)", borderRadius: 1 },
                                "& .dep--": { bgcolor: "rgba(0,0,0,0.04)", borderRadius: 1 },
                            }}
                        />
                    </div>
                </CardContent>
            </Card>
        </Container>
    );
}
