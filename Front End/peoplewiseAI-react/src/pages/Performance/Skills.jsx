/* eslint-disable react-hooks/exhaustive-deps */
import React, { useEffect, useMemo, useState } from "react";
import axios from "axios";
import {
    Box, Card, CardContent, Container, Grid, Stack, Typography,
    Button, TextField, MenuItem, Drawer, IconButton, Table,
    TableHead, TableBody, TableRow, TableCell, Chip
} from "@mui/material";
import CloseIcon from "@mui/icons-material/Close";
import AssessmentIcon from "@mui/icons-material/Assessment";
import WarningAmberIcon from "@mui/icons-material/WarningAmber";
import AutoGraphIcon from "@mui/icons-material/AutoGraph";
import ApartmentIcon from "@mui/icons-material/Apartment";
import { DataGrid } from "@mui/x-data-grid";
import {
    ResponsiveContainer, BarChart, Bar, XAxis, YAxis, CartesianGrid, Tooltip,
    PieChart, Pie, Cell, Legend, ScatterChart, Scatter, ZAxis
} from "recharts";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const http = axios.create({ baseURL: API, withCredentials: true });

/* ---------------- helpers ---------------- */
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
const num = (v, d = 0) => (v == null || v === "" || Number.isNaN(Number(v)) ? d : Number(v));

/* ---------------- small UI ---------------- */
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

function FiltersBar({ filters, setFilters, onApply, loading }) {
    return (
        <Card sx={{ height: "100%", width: { xs: "100%", md: "auto" }, ml: { md: "auto" } }}>
            <CardContent sx={{ py: 1 }}>
                <Stack direction={{ xs: "column", sm: "row" }} spacing={1.5} alignItems="center" flexWrap="wrap" useFlexGap>
                    <TextField
                        label="From" type="date" size="small" sx={{ minWidth: 100 }}
                        value={filters.from} onChange={(e) => setFilters(f => ({ ...f, from: e.target.value }))}
                        InputLabelProps={{ shrink: true }}
                    />
                    <TextField
                        label="To" type="date" size="small" sx={{ minWidth: 100 }}
                        value={filters.to} onChange={(e) => setFilters(f => ({ ...f, to: e.target.value }))}
                        InputLabelProps={{ shrink: true }}
                    />
                    <TextField
                        label="Department" select size="small" sx={{ minWidth: 140 }}
                        value={filters.dept} onChange={(e) => setFilters(f => ({ ...f, dept: e.target.value }))}
                    >
                        <MenuItem value="">All</MenuItem>
                        <MenuItem value="Engineering">Engineering</MenuItem>
                        <MenuItem value="Marketing">Marketing</MenuItem>
                        <MenuItem value="Sales">Sales</MenuItem>
                        <MenuItem value="Human Resources">Human Resources</MenuItem>
                        <MenuItem value="Support">Support</MenuItem>
                        <MenuItem value="Finance">Finance</MenuItem>
                    </TextField>
                    <Button variant="contained" onClick={onApply} disabled={loading} sx={{ minWidth: 100 }}>
                        {loading ? "Loading…" : "Apply"}
                    </Button>
                </Stack>
            </CardContent>
        </Card>
    );
}

/* ---------------- drawer ---------------- */
function EmployeeDrawer({ open, onClose, employeeId }) {
    const [data, setData] = useState({ gaps: [], recommendations: [] });
    const [err, setErr] = useState("");
    const [loading, setLoading] = useState(false);

    useEffect(() => {
        if (!open || !employeeId) return;
        (async () => {
            setLoading(true); setErr("");
            try {
                const payload = await apiGet(`/api/v1/performance/skills/employee/${employeeId}`);
                setData(payload || { gaps: [], recommendations: [] });
            } catch (e) {
                setErr(e.message || String(e));
                setData({ gaps: [], recommendations: [] });
            } finally { setLoading(false); }
        })();
    }, [open, employeeId]);

    return (
        <Drawer anchor="right" open={open} onClose={onClose} PaperProps={{ sx: { width: 520 } }}>
            <Box sx={{ p: 2 }}>
                <Stack direction="row" alignItems="center" justifyContent="space-between">
                    <Typography variant="h6">Employee Skills & Learning</Typography>
                    <IconButton onClick={onClose}><CloseIcon /></IconButton>
                </Stack>
                <Typography variant="caption" color="text.secondary">Employee ID: {employeeId || "—"}</Typography>

                {loading && <Typography sx={{ mt: 2 }}>Loading…</Typography>}
                {err && <Typography color="error" sx={{ mt: 2 }}>{err}</Typography>}

                {/* Gaps list */}
                <Typography variant="subtitle1" sx={{ mt: 2 }}>Skill Gaps</Typography>
                <Card sx={{ mb: 2 }}>
                    <Table size="small">
                        <TableHead>
                            <TableRow>
                                <TableCell>Skill</TableCell>
                                <TableCell align="right">Gap</TableCell>
                                <TableCell>Notes</TableCell>
                            </TableRow>
                        </TableHead>
                        <TableBody>
                            {(data.gaps || []).map((g, i) => (
                                <TableRow key={i}>
                                    <TableCell>{g.skill}</TableCell>
                                    <TableCell align="right">
                                        <Chip label={Number(g.gap ?? 0).toFixed(1)} size="small"
                                            color={g.gap >= 7 ? "error" : g.gap >= 4 ? "warning" : "default"} />
                                    </TableCell>
                                    <TableCell>{g.comments || ""}</TableCell>
                                </TableRow>
                            ))}
                            {(data.gaps || []).length === 0 && (
                                <TableRow><TableCell colSpan={3} align="center">No gaps</TableCell></TableRow>
                            )}
                        </TableBody>
                    </Table>
                </Card>

                {/* Recommendations */}
                <Typography variant="subtitle1">Course Recommendations</Typography>
                <Card>
                    <Table size="small">
                        <TableHead>
                            <TableRow>
                                <TableCell>Skill / Category</TableCell>
                                <TableCell>Course</TableCell>
                                <TableCell align="right">Hours</TableCell>
                                <TableCell align="right">Cost</TableCell>
                            </TableRow>
                        </TableHead>
                        <TableBody>
                            {(data.recommendations || []).flatMap((r) =>
                                (r.courses || []).map((c, i) => (
                                    <TableRow key={`${r.skill}-${c.course_id}-${i}`}>
                                        <TableCell>{r.skill}</TableCell>
                                        <TableCell>{c.title}</TableCell>
                                        <TableCell align="right">{c.hours ?? "—"}</TableCell>
                                        <TableCell align="right">{c.cost != null ? `$${Number(c.cost).toFixed(2)}` : "—"}</TableCell>
                                    </TableRow>
                                ))
                            )}
                            {(!data.recommendations || data.recommendations.length === 0) && (
                                <TableRow><TableCell colSpan={4} align="center">No recommendations</TableCell></TableRow>
                            )}
                        </TableBody>
                    </Table>
                </Card>
            </Box>
        </Drawer>
    );
}

/* ---------------- main page ---------------- */
export default function SkillsAndLD() {
    const [filters, setFilters] = useState({ from: "", to: "", dept: "" });
    const [applied, setApplied] = useState({ from: "", to: "", dept: "" });

    const [loading, setLoading] = useState(false);
    const [err, setErr] = useState("");

    const [gaps, setGaps] = useState([]);   // [{ skill, gap, count }]
    const [heat, setHeat] = useState([]);   // [{ department, skill, avg_gap }]
    const [trend, setTrend] = useState([]); // [{ month, avg_gap }]
    const [selectedSkill, setSelectedSkill] = useState("");

    const [kpi, setKpi] = useState({
        totalSkills: 0,
        avgGap: 0,
        highRiskSkills: 0,
        departments: 0,
    });

    // pie & bars palette
    const COLORS = ["#1976d2", "#26A69A", "#FF7043", "#d32f2f", "#7B1FA2", "#0097A7", "#8D6E63", "#0078d4"];

    // load gaps & heatmap
    async function loadAll() {
        setLoading(true); setErr("");
        try {
            const [g, h] = await Promise.all([
                apiGet("/api/v1/performance/skills/gaps", applied),
                apiGet("/api/v1/performance/skills/heatmap", applied),
            ]);

            const gapsArr = Array.isArray(g) ? g : [];
            const heatArr = Array.isArray(h) ? h : [];

            setGaps(gapsArr);
            setHeat(heatArr);

            const firstSkill =
                (gapsArr.length
                    ? [...gapsArr].sort((a, b) => Number(b.gap ?? 0) - Number(a.gap ?? 0))[0].skill
                    : "") || "";
            setSelectedSkill(firstSkill);

            // KPIs
            const totalSkills = gapsArr.length;
            let sum = 0, n = 0;
            for (const row of gapsArr) {
                const w = Number.isFinite(Number(row.count)) ? Number(row.count) : 1;
                const gnum = Number(row.gap);
                if (Number.isFinite(gnum)) { sum += gnum * w; n += w; }
            }
            const avgGap = n ? +(sum / n).toFixed(2) : 0;
            const highRiskSkills = gapsArr.filter(r => Number(r.gap) >= 7).length;
            const departments = new Set(heatArr.map(x => x.department)).size;

            setKpi({ totalSkills, avgGap, highRiskSkills, departments });
        } catch (e) {
            console.error(e);
            setErr(e.message || String(e));
            setGaps([]); setHeat([]); setTrend([]);
            setKpi({ totalSkills: 0, avgGap: 0, highRiskSkills: 0, departments: 0 });
        } finally {
            setLoading(false);
        }
    }

    // trend loader (bar chart uses same data)
    async function loadTrend(skill) {
        if (!skill) { setTrend([]); return; }
        try {
            const t = await apiGet("/api/v1/performance/skills/trend", { ...applied, skill });
            setTrend(Array.isArray(t) ? t : []);
        } catch {
            const g = (gaps || []).find(x => x.skill === skill);
            if (g) setTrend([{ month: "All", avg_gap: g.gap }]);
            else setTrend([]);
        }
    }

    useEffect(() => { loadAll(); }, [applied]);
    useEffect(() => { loadTrend(selectedSkill); }, [selectedSkill, applied]);

    /* ---------- Row 1 visuals: Top Gaps + Pie + Trend (bar) ---------- */
    return (
        <Container maxWidth="xl" sx={{ px: { xs: 1, sm: 2 } }}>
            {/* KPI + Filters (unchanged) */}
            <Stack direction={{ xs: "column-reverse", md: "row" }} spacing={2} sx={{ mb: 2 }} alignItems="stretch">
                <Box sx={{ flex: "1 1 auto" }}>
                    <Card sx={{ height: 110, width: 740 }}>
                        <CardContent sx={{ py: 1.25 }}>
                            <Grid container spacing={1.5}>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard icon={<AssessmentIcon />} label="SKILLS TRACKED" value={kpi.totalSkills} color="#1976d2" />
                                </Grid>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard icon={<AutoGraphIcon />} label="AVG GAP" value={kpi.avgGap.toFixed(2)} color="#26A69A" />
                                </Grid>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard icon={<WarningAmberIcon />} label="HIGH-RISK" value={kpi.highRiskSkills} color="#d32f2f" />
                                </Grid>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard icon={<ApartmentIcon />} label="DEPARTMENTS" value={kpi.departments} color="#FF7043" />
                                </Grid>
                            </Grid>
                        </CardContent>
                    </Card>
                </Box>

                <Box sx={{ height: 110, width: 720 }}>
                    <FiltersBar
                        filters={filters}
                        setFilters={setFilters}
                        loading={loading}
                        onApply={() => setApplied(filters)}
                    />
                    {err && <Typography variant="caption" color="error" sx={{ mt: 1 }}>{err}</Typography>}
                </Box>
            </Stack>

            {/* Row 1: Top Gaps | Pie | Trend (Bar) */}
            <Grid container spacing={3} sx={{ mb: 2 }}>
                {/* Top Gaps (vertical bars) */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 400, width: 450, bgcolor: "#f3f6f9" }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>Top Skill Gaps</Typography>
                            <ResponsiveContainer width="100%" height="85%">
                                <BarChart data={gaps} layout="vertical" margin={{ top: 8, right: 12, left: 12, bottom: 8 }}>
                                    <CartesianGrid strokeDasharray="3 3" />
                                    <XAxis type="number" />
                                    <YAxis dataKey="skill" type="category" width={120} />
                                    <Tooltip />
                                    <Bar dataKey="gap" radius={[0, 6, 6, 0]} onClick={(d) => setSelectedSkill(d?.skill || "")}>
                                        {gaps.map((_, i) => (
                                            <Cell key={i} fill={COLORS[i % COLORS.length]} />
                                        ))}
                                    </Bar>
                                </BarChart>
                            </ResponsiveContainer>
                            {!gaps.length && <Typography variant="body2" color="text.secondary">No data</Typography>}
                        </CardContent>
                    </Card>
                </Grid>

                {/* Pie (distribution by gap) */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 400, width: 450, bgcolor: "#fef9f4" }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>Skill Distribution</Typography>
                            <ResponsiveContainer width="100%" height="85%">
                                <PieChart>
                                    <Pie
                                        data={gaps.map(g => ({ name: g.skill, value: g.gap }))}
                                        cx="50%" cy="50%" outerRadius={120} label
                                    >
                                        {gaps.map((_, i) => (
                                            <Cell key={i} fill={COLORS[i % COLORS.length]} />
                                        ))}
                                    </Pie>
                                    <Tooltip />
                                </PieChart>
                            </ResponsiveContainer>
                        </CardContent>
                    </Card>
                </Grid>

                {/* Trend (bar chart) */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 400, width: 450, bgcolor: "#f5f5ff" }}>
                        <CardContent sx={{ height: 1 }}>
                            <Stack direction="row" alignItems="center" spacing={2} sx={{ mb: 1 }}>
                                <Typography variant="subtitle1">Skill Trend</Typography>
                                <TextField
                                    label="Skill" size="small" sx={{ minWidth: 180 }}
                                    value={selectedSkill}
                                    onChange={(e) => setSelectedSkill(e.target.value)}
                                    select
                                >
                                    {gaps.map((g) => <MenuItem key={g.skill} value={g.skill}>{g.skill}</MenuItem>)}
                                </TextField>
                            </Stack>
                            <ResponsiveContainer width="100%" height="80%">
                                <BarChart data={trend.map(t => ({ month: String(t.month).slice(0, 7), avg: Number(t.avg_gap) }))}>
                                    <CartesianGrid strokeDasharray="3 3" />
                                    <XAxis dataKey="month" />
                                    <YAxis />
                                    <Tooltip />
                                    <Legend />
                                    <Bar dataKey="avg" radius={[4, 4, 0, 0]}>
                                        {trend.map((_, i) => (
                                            <Cell key={i} fill={COLORS[i % COLORS.length]} />
                                        ))}
                                    </Bar>
                                </BarChart>
                            </ResponsiveContainer>
                            {!trend.length && <Typography variant="body2" color="text.secondary">No data</Typography>}
                        </CardContent>
                    </Card>
                </Grid>
            </Grid>

            {/* Row 2: Department × Skill (DataGrid) + Bubble */}
            <Grid container spacing={3}>
                {/* Department × Skill (Avg Gap) — DataGrid with borders, scroll & pagination */}
                <Grid item xs={12} md={7}>
                    <Card sx={{ height: 460, width: 920, bgcolor: "#f7fdf9" }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>Department × Skill (Avg Gap)</Typography>
                            <Box sx={{ height: 380, width: "100%", bgcolor: "#f7fdf9" }}>
                                <DataGrid
                                    rows={heat.map((r, i) => ({ id: i + 1, ...r }))}
                                    columns={[
                                        { field: "department", headerName: "Department", flex: 1, minWidth: 180 },
                                        { field: "skill", headerName: "Skill", flex: 1, minWidth: 160 },
                                        {
                                            field: "avg_gap", headerName: "Avg Gap", width: 120,
                                            renderCell: ({ value }) => {
                                                const v = Number(value ?? 0);
                                                const color = v >= 7 ? "error" : v >= 4 ? "warning" : "success";
                                                return <Chip label={v.toFixed(1)} color={color} size="small" />;
                                            }
                                        }
                                    ]}
                                    pageSizeOptions={[10, 20, 50]}
                                    initialState={{ pagination: { paginationModel: { pageSize: 10 } } }}
                                    disableRowSelectionOnClick
                                    sx={{
                                        border: theme => `1px solid ${theme.palette.divider}`,
                                        "& .MuiDataGrid-columnHeaders": { bgcolor: "#e8f5e9" },
                                    }}
                                />
                            </Box>
                        </CardContent>
                    </Card>
                </Grid>

                {/* Bubble chart — responsive & right-sized */}
                <Grid item xs={12} md={5}>
                    <Card sx={{ height: 460, width: 460, bgcolor: "#f4fcff" }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>Skill Bubble Chart</Typography>
                            <Box sx={{ width: "100%", height: 380 }}>
                                <ResponsiveContainer width="100%" height="100%">
                                    <ScatterChart margin={{ top: 10, right: 10, bottom: 10, left: 10 }}>
                                        <CartesianGrid />
                                        <XAxis type="number" dataKey="avg_gap" name="Avg Gap" domain={[0, "dataMax"]} />
                                        <YAxis type="category" dataKey="department" name="Department" width={120} />
                                        {/* Keep bubbles readable: smaller size range */}
                                        <ZAxis type="number" dataKey="avg_gap" range={[60, 180]} />
                                        <Tooltip cursor={{ strokeDasharray: "3 3" }} />
                                        <Scatter name="Gap" data={heat} fill="#0078d4" />
                                    </ScatterChart>
                                </ResponsiveContainer>
                            </Box>
                        </CardContent>
                    </Card>
                </Grid>
            </Grid>
        </Container>
    );
}
