/* eslint-disable react-hooks/exhaustive-deps */
import React, { useEffect, useMemo, useState } from "react";
import {
    Container, Card, CardContent, Grid, Box, Stack, Typography,
    TextField, MenuItem, Button, Chip
} from "@mui/material";
import { DataGrid } from "@mui/x-data-grid";
import AssignmentTurnedInIcon from "@mui/icons-material/AssignmentTurnedIn";
import WarningAmberIcon from "@mui/icons-material/WarningAmber";
import EventAvailableIcon from "@mui/icons-material/EventAvailable";
import ApartmentIcon from "@mui/icons-material/Apartment";
import {
    ResponsiveContainer, CartesianGrid, Tooltip as RechartsTooltip, Legend,
    PieChart, Pie, Cell, LineChart, Line, ScatterChart, Scatter, XAxis, YAxis, ZAxis
} from "recharts";

/* ---------- API helper (unchanged) ---------- */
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
    if (!res.ok)
        throw new Error((json && (json.detail || json.message || json.error?.message)) || `${res.status} ${res.statusText}`);
    return json;
}

const coalesceArray = (x) => {
    if (Array.isArray(x)) return x;
    if (x && Array.isArray(x.items)) return x.items;
    if (x && x.data && Array.isArray(x.data)) return x.data;
    if (x && x.results && Array.isArray(x.results)) return x.results;
    return [];
};
const num = (v, d = 0) => (v == null || v === "" || Number.isNaN(Number(v)) ? d : Number(v));
const str = (v, d = "") => (v == null ? d : String(v));

/* ---------- Small UI: KPI & Filters (unchanged) ---------- */
function KPICard({ icon, label, value, suffix, color = "#1976d2" }) {
    return (
        <Card sx={{ height: 90, borderLeft: `5px solid ${color}`, bgcolor: `${color}10` }}>
            <CardContent sx={{ py: 1.25 }}>
                <Stack direction="row" spacing={1.75} alignItems="center">
                    <Box sx={{ "& svg": { fontSize: 28 }, color }}>{icon}</Box>
                    <Box>
                        <Typography variant="overline" color="text.secondary">{label}</Typography>
                        <Typography variant="h6" sx={{ lineHeight: 1.1 }}>
                            {value ?? "—"}{suffix || ""}
                        </Typography>
                    </Box>
                </Stack>
            </CardContent>
        </Card>
    );
}

function FiltersCard({ filters, setFilters, loading, onApply }) {
    return (
        <Card sx={{ height: 110 }}>
            <CardContent sx={{ py: 1.25 }}>
                <Stack direction={{ xs: "column", sm: "row" }} spacing={1.5} alignItems="center">
                    <TextField
                        label="From" type="date" size="small" value={filters.from}
                        onChange={(e) => setFilters(f => ({ ...f, from: e.target.value }))}
                        InputLabelProps={{ shrink: true }} sx={{ minWidth: 140 }}
                    />
                    <TextField
                        label="To" type="date" size="small" value={filters.to}
                        onChange={(e) => setFilters(f => ({ ...f, to: e.target.value }))}
                        InputLabelProps={{ shrink: true }} sx={{ minWidth: 140 }}
                    />
                    <TextField
                        label="Department" select size="small" value={filters.dept}
                        onChange={(e) => setFilters(f => ({ ...f, dept: e.target.value }))}
                        sx={{ minWidth: 180 }}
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

/* ---------- Page ---------- */
export default function Objectives() {
    const [filters, setFilters] = useState({ from: "", to: "", dept: "" });
    const [applied, setApplied] = useState({ from: "", to: "", dept: "" });

    // KPIs
    const [objTotal, setObjTotal] = useState(0);
    const [objOverdue, setObjOverdue] = useState(0);
    const [objUpcoming, setObjUpcoming] = useState(0);
    const [deptCount, setDeptCount] = useState(0);

    // Charts + table
    const [statusRows, setStatusRows] = useState([]); // [{group_key, count}]
    const [trends, setTrends] = useState([]);         // [{month,label,avg}]
    const [reviews, setReviews] = useState([]);       // table rows
    const [loading, setLoading] = useState(false);
    const [err, setErr] = useState("");

    useEffect(() => {
        let cancelled = false;
        const isCancelled = () => cancelled;

        (async () => {
            setLoading(true); setErr("");
            const q = { ...applied };
            try {
                const [kpisRes, statusRes, trendsRes, reviewsRes] = await Promise.allSettled([
                    apiGet("/api/v1/performance/objectives/kpis", q),
                    apiGet("/api/v1/performance/objectives/status", q),
                    apiGet("/api/v1/performance/trends", q),
                    apiGet("/api/v1/performance/reviews", { ...q, page: 1, size: 200 }),
                ]);
                if (isCancelled()) return;

                // KPIs
                if (kpisRes.status === "fulfilled" && kpisRes.value) {
                    const raw = kpisRes.value;
                    const k = Array.isArray(raw)
                        ? raw[0] || {}
                        : raw.data && Array.isArray(raw.data)
                            ? raw.data[0] || {}
                            : raw;

                    setObjTotal(num(k.total_objectives ?? k.total ?? k.count ?? 0));
                    setObjOverdue(num(k.overdue ?? k.overdue_objectives ?? 0));
                    setObjUpcoming(num(k.upcoming ?? k.upcoming_objectives ?? 0));
                } else {
                    setObjTotal(0); setObjOverdue(0); setObjUpcoming(0);
                    setErr(prev => prev || (kpisRes.reason?.message || "Failed to load KPI data."));
                }

                // Objectives by group (status)
                if (statusRes.status === "fulfilled") {
                    const arr = coalesceArray(statusRes.value).map((r, i) => ({
                        id: i + 1,
                        group_key: str(r.group_key || "All"),
                        count: num(r.count),
                    }));
                    setStatusRows(arr);
                } else {
                    setStatusRows([]);
                }

                // Trends (Avg Score Trend)
                if (trendsRes.status === "fulfilled") {
                    const trend = coalesceArray(trendsRes.value).map((r, i) => ({
                        id: i + 1,
                        month: str(r.month || r.label || ""),
                        avg: num(r.avg),
                    }));
                    setTrends(trend);
                } else setTrends([]);

                // Reviews table
                if (reviewsRes.status === "fulfilled") {
                    const items = reviewsRes.value?.items ?? coalesceArray(reviewsRes.value);
                    const rows = items.map((r, i) => ({
                        id: r.id ?? r.manager_review_id ?? `${r.employee_id}-${i + 1}`,
                        employee: str(r.employee || `${r.first_name ?? ""} ${r.last_name ?? ""}`.trim()),
                        department: str(r.department || r.dept || r.department_name || "—"),
                        role: str(r.role || r.job_title || ""),
                        score: r.score != null ? num(r.score) : (r.manager_rating != null ? num(r.manager_rating) : null),
                        lastReview: r.lastReview || r.review_date || "",
                    }));
                    setReviews(rows);
                    setDeptCount(new Set(rows.map(x => x.department || "—")).size);
                } else {
                    setReviews([]); setDeptCount(0);
                }

            } catch (e) {
                if (!isCancelled()) {
                    console.error(e);
                    setErr("Failed to load objectives data.");
                    setStatusRows([]); setTrends([]); setReviews([]);
                    setObjTotal(0); setObjOverdue(0); setObjUpcoming(0); setDeptCount(0);
                }
            } finally {
                if (!isCancelled()) setLoading(false);
            }
        })();

        return () => { cancelled = true; };
    }, [applied]);

    /* ---------- Derived visuals ---------- */
    // Roles in requested order for the side list (and to map pie/bubble colors consistently)
    const ROLE_ORDER = [
        "Business Analyst",
        "HR Manager",
        "Marketing Manager",
        "Others",
        "Sales Representative",
        "Senior Software Engineer",
        "Software Engineer",
    ];

    // Prepare data: top roles + Others for pie/bubbles
    const pieData = useMemo(() => {
        if (!statusRows.length) return [];
        const byRole = [...statusRows]; // [{group_key,count}]
        const whitelisted = new Set(ROLE_ORDER.filter(r => r !== "Others"));
        let othersCount = 0;
        const base = [];

        for (const r of byRole) {
            const role = r.group_key;
            if (whitelisted.has(role)) {
                base.push({ name: role, value: r.count });
            } else {
                othersCount += r.count;
            }
        }
        // Ensure each whitelisted role exists (0 when absent)
        const ensured = ROLE_ORDER
            .filter(r => r !== "Others")
            .map(role => {
                const found = base.find(b => b.name === role);
                return found || { name: role, value: 0 };
            });

        const result = [...ensured];
        if (othersCount > 0) result.push({ name: "Others", value: othersCount });
        return result;
    }, [statusRows]);

    // Bubble chart dataset (use same roles/colors as pie)
    const bubbleData = useMemo(() => {
        // Map to { role, count }
        const map = new Map(pieData.map(d => [d.name, d.value]));
        return ROLE_ORDER.map(role => ({
            role,
            count: num(map.get(role) || 0),
        }));
    }, [pieData]);

    // Colors for roles (consistent across pie + bubbles + list)
    const ROLE_COLORS = {
        "Business Analyst": "#42a5f5",
        "HR Manager": "#7e57c2",
        "Marketing Manager": "#26a69a",
        "Others": "#9e9e9e",
        "Sales Representative": "#ffa726",
        "Senior Software Engineer": "#ab47bc",
        "Software Engineer": "#ef5350",
    };
    const pieColors = ROLE_ORDER.map(r => ROLE_COLORS[r] || "#1976d2");

    // Latest Reviews table columns (unchanged fields)
    const columns = [
        { field: "employee", headerName: "Employee", flex: 1, minWidth: 170 },
        { field: "role", headerName: "Role", flex: 1, minWidth: 140 },
        { field: "department", headerName: "Department", width: 170 },
        {
            field: "score", headerName: "Score", width: 110,
            renderCell: (p) => {
                const v = num(p.value);
                return (
                    <Chip
                        size="small"
                        label={Number.isFinite(v) ? v.toFixed(2) : "—"}
                        color={v >= 8 ? "success" : v >= 6 ? "primary" : "default"}
                    />
                );
            },
        },
        { field: "lastReview", headerName: "Last Review", width: 130 },
    ];

    // Department tinting in table without changing columns
    const getCellClassName = (params) => {
        if (params.field !== "department") return "";
        const slug = String(params.value || "Other").toLowerCase().replace(/[^a-z0-9]+/g, "-");
        return `dep-${slug}`;
    };

    return (
        <Container maxWidth="xl" sx={{ px: { xs: 1, sm: 2 } }}>
            {/* KPIs + Filters (unchanged) */}
            <Stack direction={{ xs: "column-reverse", md: "row" }} spacing={2} sx={{ mb: 2 }} alignItems="stretch">
                <Box sx={{ flex: "1 1 auto" }}>
                    <Card sx={{ height: 110, width: 780 }}>
                        <CardContent sx={{ py: 1.25 }}>
                            <Grid container spacing={2}>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard icon={<AssignmentTurnedInIcon />} label="TOTAL OBJECTIVES" value={objTotal} color="#1976d2" />
                                </Grid>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard icon={<WarningAmberIcon />} label="OVERDUE" value={objOverdue} color="#d32f2f" />
                                </Grid>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard icon={<EventAvailableIcon />} label="UPCOMING" value={objUpcoming} color="#2e7d32" />
                                </Grid>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard icon={<ApartmentIcon />} label="DEPARTMENTS" value={deptCount} color="#FF7043" />
                                </Grid>
                            </Grid>
                        </CardContent>
                    </Card>
                </Box>

                <Box sx={{ minWidth: { md: 660 }, width: { md: 420 } }}>
                    <FiltersCard
                        filters={filters}
                        setFilters={setFilters}
                        loading={loading}
                        onApply={() => setApplied(filters)}
                    />
                    {err ? <Typography variant="caption" color="error" sx={{ mt: 1, display: "block" }}>{err}</Typography> : null}
                </Box>
            </Stack>

            {/* Row 1: LEFT Avg Score Trend · MIDDLE Pie + List · RIGHT Bubble */}
            <Grid container spacing={2} sx={{ mb: 2 }}>
                {/* LEFT: Avg Score Trend */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 380, width: 425 }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>Avg Score Trend</Typography>
                            <Box sx={{ width: "100%", height: "85%" }}>
                                <ResponsiveContainer width="100%" height="100%">
                                    <LineChart data={trends}>
                                        <CartesianGrid strokeDasharray="3 3" />
                                        <XAxis dataKey="month" />
                                        <YAxis domain={[0, 10]} />
                                        <RechartsTooltip />
                                        <Line
                                            type="monotone"
                                            dataKey="avg"
                                            stroke="#7C4DFF"
                                            strokeWidth={3}
                                            dot={{ r: 4 }}
                                            activeDot={{ r: 6 }}
                                            isAnimationActive={false}
                                        />
                                    </LineChart>
                                </ResponsiveContainer>
                            </Box>
                            {!trends.length && <Typography variant="body2" color="text.secondary">No data</Typography>}
                        </CardContent>
                    </Card>
                </Grid>

                {/* MIDDLE: Share by Role (Pie) + Side List */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 380, width: 500 }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>Share by Role</Typography>
                            <Stack direction="row" spacing={2} sx={{ height: "85%" }}>
                                <Box sx={{ flex: "0 0 58%" }}>
                                    <ResponsiveContainer width="100%" height="100%">
                                        <PieChart>
                                            <Pie
                                                data={pieData}
                                                dataKey="value"
                                                nameKey="name"
                                                innerRadius={58}
                                                outerRadius={94}
                                                paddingAngle={3}
                                                isAnimationActive={false}
                                                label={({ name, percent }) => `${(percent * 100).toFixed(0)}%`}
                                            >
                                                {pieData.map((e, i) => (
                                                    <Cell key={e.name} fill={pieColors[i % pieColors.length]} />
                                                ))}
                                            </Pie>
                                            <RechartsTooltip />
                                        </PieChart>
                                    </ResponsiveContainer>
                                </Box>
                                <Box sx={{ flex: "1 1 auto", display: "flex", flexDirection: "column", gap: 1, overflowY: "auto" }}>
                                    {ROLE_ORDER.map((role) => {
                                        const entry = pieData.find(p => p.name === role) || { value: 0 };
                                        const color = ROLE_COLORS[role] || "#1976d2";
                                        return (
                                            <Stack key={role} direction="row" spacing={1} alignItems="center">
                                                <Box sx={{ width: 12, height: 12, borderRadius: 0.75, bgcolor: color }} />
                                                <Typography variant="body2" sx={{ flex: 1 }}>{role}</Typography>
                                                <Chip size="small" label={entry.value} sx={{ bgcolor: `${color}1A` }} />
                                            </Stack>
                                        );
                                    })}
                                </Box>
                            </Stack>
                            {!pieData.length && <Typography variant="body2" color="text.secondary">No data</Typography>}
                        </CardContent>
                    </Card>
                </Grid>

                {/* RIGHT: Objectives by Role (Bubble) */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 380, width: 450 }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>Objectives by Role</Typography>
                            <Box sx={{ width: "100%", height: "85%" }}>
                                <ResponsiveContainer width="100%" height="100%">
                                    <ScatterChart margin={{ top: 8, right: 16, left: 0, bottom: 16 }}>
                                        <CartesianGrid strokeDasharray="3 3" />
                                        <XAxis
                                            type="number"
                                            dataKey="count"
                                            name="Objectives"
                                            tickFormatter={(v) => `${v}`}
                                            domain={[0, Math.max(1, ...bubbleData.map(d => d.count))]}
                                        />
                                        <YAxis type="category" dataKey="role" name="Role" width={150} />
                                        <ZAxis type="number" dataKey="count" range={[80, 380]} />
                                        <RechartsTooltip cursor={{ strokeDasharray: "3 3" }} formatter={(v, n) => [v, n]} />
                                        <Scatter name="Roles" data={bubbleData}>
                                            {bubbleData.map((d, i) => (
                                                <Cell key={d.role} fill={ROLE_COLORS[d.role] || "#1976d2"} />
                                            ))}
                                        </Scatter>
                                    </ScatterChart>
                                </ResponsiveContainer>
                            </Box>
                            {!bubbleData.length && <Typography variant="body2" color="text.secondary">No data</Typography>}
                        </CardContent>
                    </Card>
                </Grid>
            </Grid>

            {/* Table (full width, colored) */}
            <Card>
                <CardContent>
                    <Typography variant="subtitle1" sx={{ mb: 1 }}>Latest Reviews</Typography>
                    <Box sx={{ height: 520, width: "100%" }}>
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
                                "& .MuiDataGrid-row:nth-of-type(odd)": { bgcolor: "rgba(0,0,0,0.025)" },
                                "& .dep-engineering": { bgcolor: "rgba(25,118,210,0.10)", borderRadius: 1 },
                                "& .dep-marketing": { bgcolor: "rgba(255,112,67,0.12)", borderRadius: 1 },
                                "& .dep-sales": { bgcolor: "rgba(124,77,255,0.12)", borderRadius: 1 },
                                "& .dep-human-resources": { bgcolor: "rgba(156,204,101,0.18)", borderRadius: 1 },
                                "& .dep-support": { bgcolor: "rgba(38,198,218,0.14)", borderRadius: 1 },
                                "& .dep-finance": { bgcolor: "rgba(233,30,99,0.10)", borderRadius: 1 },
                                "& .dep--": { bgcolor: "rgba(0,0,0,0.04)", borderRadius: 1 },
                            }}
                        />
                    </Box>
                </CardContent>
            </Card>
        </Container>
    );
}
