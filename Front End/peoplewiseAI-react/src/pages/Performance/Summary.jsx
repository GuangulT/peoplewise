/* eslint-disable react-hooks/exhaustive-deps */
import React, { useEffect, useMemo, useState } from "react";
import {
    Container, Card, CardContent, Typography, Chip, Box, MenuItem,
    Stack, Button, Drawer, IconButton, Table, TableHead, TableBody, TableRow,
    TableCell, TextField, Divider, Avatar, List, ListItem, ListItemText, ListItemIcon
} from "@mui/material";
import Grid from '@mui/material/Grid';
import AssessmentIcon from "@mui/icons-material/Assessment";
import CloseIcon from "@mui/icons-material/Close";
import TrendingUpIcon from "@mui/icons-material/TrendingUp";
import ApartmentIcon from "@mui/icons-material/Apartment";
import TaskAltIcon from "@mui/icons-material/TaskAlt";
import SickIcon from "@mui/icons-material/Sick";
import EventBusyIcon from "@mui/icons-material/EventBusy";
import WorkOutlineIcon from "@mui/icons-material/WorkOutline";
import HomeWorkIcon from "@mui/icons-material/HomeWork";
import {
    LineChart, Line, XAxis, YAxis, CartesianGrid, ResponsiveContainer,
    BarChart, Bar, Tooltip as RechartsTooltip, PieChart, Pie, Cell, ScatterChart,
    Scatter, ZAxis, LabelList
} from "recharts";
import { DataGrid } from "@mui/x-data-grid";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";

/* ------------ tiny fetcher (unchanged signature) ------------ */
async function apiGet(path, params = {}) {
    const token = localStorage.getItem("access_token");
    const qs = new URLSearchParams(
        Object.fromEntries(Object.entries(params).filter(([, v]) => v !== "" && v != null))
    );
    const url = `${API}${path}${qs.toString() ? `?${qs}` : ""}`;
    const res = await fetch(url, {
        headers: token ? { Authorization: `Bearer ${token}` } : {},
        credentials: "include",
    });
    let payload = null;
    try { payload = await res.json(); } catch { }
    if (!res.ok) {
        const msg = (payload && (payload.detail || payload.message || payload.error?.message)) ||
            `${res.status} ${res.statusText}`;
        throw new Error(msg);
    }
    return payload;
}

/* ------------ utils & parsers ------------ */
const num = (v, d = 0) => (v == null || v === "" || Number.isNaN(Number(v)) ? d : Number(v));
const str = (v, d = "") => (v == null ? d : String(v));
const coalesceArray = (x) => {
    if (Array.isArray(x)) return x;
    if (x && Array.isArray(x.items)) return x.items;
    if (x && x.data && Array.isArray(x.data)) return x.data;
    if (x && x.results && Array.isArray(x.results)) return x.results;
    return [];
};

function parseSummary(s) {
    if (!s || typeof s !== "object") return null;
    return {
        employeesReviewed: s.employees_reviewed ?? s.employeesReviewed ?? s.reviewed ?? 0,
        avgScore: num(s.avg_score ?? s.avgScore ?? s.avg ?? 0),
    };
}
function parseDistribution(d) {
    if (!Array.isArray(d)) return [];
    return d.map((row) => ({
        bucket: String(row.bucket ?? row.rating ?? row.range ?? ""),
        count: num(row.count ?? row.value ?? 0),
    }));
}
function parseReviews(r) {
    const arr = coalesceArray(r);
    return arr.map((row, idx) => {
        const first = row.first_name ?? row.firstName ?? "";
        const last = row.last_name ?? row.lastName ?? "";
        const employeeCandidate = row.employee ?? row.employee_name ?? row.employeeName ?? `${first} ${last}`.trim();
        const employee = employeeCandidate && employeeCandidate.length > 0 ? employeeCandidate : "(unknown)";
        const managerCandidate =
            row.manager ?? row.manager_name ?? row.managerName ??
            [row.manager_first_name, row.manager_last_name].filter(Boolean).join(" ");
        const manager = managerCandidate && managerCandidate.length > 0 ? managerCandidate : "";
        const role = row.role ?? row.job_title ?? row.title ?? "";
        const scoreRaw = row.score ?? row.manager_rating ?? row.self_rating ?? row.average_score;
        const score = typeof scoreRaw === "number" ? scoreRaw : Number(scoreRaw ?? 0);
        const dept = row.department ?? row.dept ?? "";
        const lastReviewRaw =
            row.last_review ?? row.review_date ?? row.submission_date ?? row.updated_at ?? row.created_at ?? null;
        const lastReview = lastReviewRaw ? String(lastReviewRaw).slice(0, 10) : "";
        return {
            id: row.id ?? row.objective_id ?? row.review_id ?? idx + 1,
            employeeId: row.employee_id ?? row.emp_id ?? row.empId ?? null,
            employee, role, manager, score, department: dept,
            status: row.status ?? row.state ?? (row.overdue ? "Overdue" : "Submitted"),
            lastReview,
        };
    });
}

function fmtDate(d) { if (!d) return ""; const s = String(d); return /^\d{4}-\d{2}-\d{2}/.test(s) ? s.slice(0, 10) : s; }
function parseObjectives(x) { const a = coalesceArray(x); return a.map((r, i) => ({ id: r.id ?? r.objective_id ?? i + 1, text: r.text ?? r.objective_text ?? r.title ?? "", due: fmtDate(r.due ?? r.due_date ?? r.target_date ?? "") })); }
function parseSelfAssess(x) { const a = coalesceArray(x); return a.map((r, i) => ({ id: r.id ?? r.assessment_id ?? i + 1, objectiveId: r.objective_id ?? r.objectiveId ?? "", rating: num(r.rating ?? r.self_rating ?? r.score ?? 0), date: fmtDate(r.date ?? r.assessed_at ?? r.created_at ?? r.updated_at ?? "") })); }
function parseMgrReviews(x) { const a = coalesceArray(x); return a.map((r, i) => ({ id: r.id ?? r.manager_review_id ?? i + 1, objectiveId: r.objective_id ?? r.objectiveId ?? "", rating: num(r.manager_rating ?? r.rating ?? r.score ?? 0), date: fmtDate(r.review_date ?? r.date ?? r.updated_at ?? "") })); }
function parseScores(x) { const a = coalesceArray(x); return a.map((r, i) => ({ id: r.id ?? r.score_id ?? i + 1, year: num(r.year ?? r.review_year ?? r.period ?? new Date().getFullYear()), score: num(r.score ?? r.average_score ?? r.avg ?? 0) })); }

/* NEW: parseAttendance that was missing */
function parseAttendance(x) {
    const a = coalesceArray(x);
    return a.map((r, i) => {
        // Try common shapes
        const id = r.id ?? r.attendance_id ?? i + 1;
        const date =
            fmtDate(r.date ?? r.day ?? r.check_in_at ?? r.created_at ?? r.period ?? "");
        const status =
            r.status ?? r.state ?? r.type ?? r.category ?? "";
        // Normalize timestamps if present
        const ciRaw = r.check_in_at ?? r.checkIn ?? r.start_time ?? r.clock_in;
        const coRaw = r.check_out_at ?? r.checkOut ?? r.end_time ?? r.clock_out;
        const checkIn = ciRaw ? String(ciRaw).replace("T", " ").slice(0, 16) : "";
        const checkOut = coRaw ? String(coRaw).replace("T", " ").slice(0, 16) : "";
        const notes = r.notes ?? r.comment ?? "";

        return { id, date, status, checkIn, checkOut, notes };
    });
}

/* ------------ Drawer ------------ */
function EmployeeReviewDrawer({ open, onClose, selected, data, loading, error }) {
    const { objectives = [], selfAssessments = [], managerReviews = [], scores = [], attendance = [] } = data ?? {};
    return (
        <Drawer anchor="right" open={open} onClose={onClose} PaperProps={{ sx: { width: 540 } }}>
            <Box sx={{ p: 2 }}>
                <Stack direction="row" alignItems="center" justifyContent="space-between" sx={{ mb: 1 }}>
                    <Typography variant="h6">Employee Review</Typography>
                    <IconButton onClick={onClose}><CloseIcon /></IconButton>
                </Stack>
                <Typography variant="subtitle2" color="text.secondary" sx={{ mb: 2 }}>
                    {(selected?.employeeName ?? "") + (selected?.employeeId ? ` (ID: ${selected.employeeId})` : "")}
                </Typography>

                {loading && <Typography>Loading details…</Typography>}
                {error && <Typography color="error" sx={{ mb: 2 }}>{error}</Typography>}

                <Typography variant="subtitle1" sx={{ mt: 1 }}>Objectives</Typography>
                <Card sx={{ mb: 2 }}>
                    <Table size="small">
                        <TableHead><TableRow><TableCell>Text</TableCell><TableCell>Due</TableCell></TableRow></TableHead>
                        <TableBody>
                            {objectives.map(o => (<TableRow key={o.id}><TableCell>{o.text}</TableCell><TableCell>{o.due}</TableCell></TableRow>))}
                            {objectives.length === 0 && (<TableRow><TableCell colSpan={2} align="center">No objectives</TableCell></TableRow>)}
                        </TableBody>
                    </Table>
                </Card>

                <Typography variant="subtitle1">Self Assessments</Typography>
                <Card sx={{ mb: 2 }}>
                    <Table size="small">
                        <TableHead><TableRow><TableCell>Objective</TableCell><TableCell>Rating</TableCell><TableCell>Date</TableCell></TableRow></TableHead>
                        <TableBody>
                            {selfAssessments.map(s => (
                                <TableRow key={s.id}>
                                    <TableCell>{s.objectiveId ?? ""}</TableCell>
                                    <TableCell>{Number.isFinite(s.rating) ? s.rating.toFixed(2) : "-"}</TableCell>
                                    <TableCell>{s.date}</TableCell>
                                </TableRow>
                            ))}
                            {selfAssessments.length === 0 && (<TableRow><TableCell colSpan={3} align="center">No self assessments</TableCell></TableRow>)}
                        </TableBody>
                    </Table>
                </Card>

                <Typography variant="subtitle1">Manager Reviews</Typography>
                <Card sx={{ mb: 2 }}>
                    <Table size="small">
                        <TableHead><TableRow><TableCell>Objective</TableCell><TableCell>Rating</TableCell><TableCell>Date</TableCell></TableRow></TableHead>
                        <TableBody>
                            {managerReviews.map(m => (
                                <TableRow key={m.id}>
                                    <TableCell>{m.objectiveId ?? ""}</TableCell>
                                    <TableCell>{Number.isFinite(m.rating) ? m.rating.toFixed(2) : "-"}</TableCell>
                                    <TableCell>{m.date}</TableCell>
                                </TableRow>
                            ))}
                            {managerReviews.length === 0 && (<TableRow><TableCell colSpan={3} align="center">No manager reviews</TableCell></TableRow>)}
                        </TableBody>
                    </Table>
                </Card>

                <Typography variant="subtitle1">Past Scores</Typography>
                <Card sx={{ mb: 2 }}>
                    <Table size="small">
                        <TableHead><TableRow><TableCell>Year</TableCell><TableCell>Score</TableCell></TableRow></TableHead>
                        <TableBody>
                            {scores.map(s => (<TableRow key={s.id}><TableCell>{s.year}</TableCell><TableCell>{Number.isFinite(s.score) ? s.score.toFixed(2) : "-"}</TableCell></TableRow>))}
                            {scores.length === 0 && (<TableRow><TableCell colSpan={2} align="center">No scores</TableCell></TableRow>)}
                        </TableBody>
                    </Table>
                </Card>

                <Typography variant="subtitle1" sx={{ mt: 2 }}>Attendance (Last 30 Days)</Typography>
                <Card>
                    <Table size="small">
                        <TableHead><TableRow><TableCell>Date</TableCell><TableCell>Status</TableCell><TableCell>Check-in</TableCell><TableCell>Check-out</TableCell><TableCell>Notes</TableCell></TableRow></TableHead>
                        <TableBody>
                            {attendance.map(a => (
                                <TableRow key={a.id}>
                                    <TableCell>{a.date}</TableCell>
                                    <TableCell>{a.status || "—"}</TableCell>
                                    <TableCell>{a.checkIn || "—"}</TableCell>
                                    <TableCell>{a.checkOut || "—"}</TableCell>
                                    <TableCell>{a.notes || ""}</TableCell>
                                </TableRow>
                            ))}
                            {attendance.length === 0 && (<TableRow><TableCell colSpan={5} align="center">No attendance records in this window</TableCell></TableRow>)}
                        </TableBody>
                    </Table>
                </Card>
            </Box>
        </Drawer>
    );
}

/* ------------ Small UI ------------ */
function KPICard({ icon, label, value, sub, color = "#1976d2" }) {
    return (
        <Card sx={{ height: "100%", borderLeft: `5px solid ${color}`, bgcolor: `${color}10` }}>
            <CardContent sx={{ py: 1 }}>
                <Stack direction="row" alignItems="center" spacing={2}>
                    <Box sx={{ "& svg": { fontSize: 28 }, color }}>{icon}</Box>
                    <Box>
                        <Typography variant="overline" color="text.secondary">{label}</Typography>
                        <Typography variant="h5" sx={{ lineHeight: 1.15 }}>{value ?? "—"}</Typography>
                        {sub ? <Typography variant="caption" color="text.secondary">{sub}</Typography> : null}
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
                        sx={{ minWidth: 140 }}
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

/* ------------ main ------------ */
export default function Summary() {
    const [filters, setFilters] = useState({ from: "", to: "", dept: "" });
    const [applied, setApplied] = useState({ from: "", to: "", dept: "" });

    // base summary/reviews
    const [summary, setSummary] = useState(null);
    const [distribution, setDistribution] = useState([]);
    const [reviews, setReviews] = useState([]);

    // extra data for visuals
    const [skillsGaps, setSkillsGaps] = useState([]);
    const [objStatus, setObjStatus] = useState([]);       // [{group_key,count}] -> normalized
    const [alignRows, setAlignRows] = useState([]);       // raw alignment rows
    const [attendanceSummary, setAttendanceSummary] = useState(null); // {Present, Remote, PTO, Sick, Absent}
    const [mgrBubbles, setMgrBubbles] = useState([]);

    const [loading, setLoading] = useState(false);
    const [err, setErr] = useState("");

    const [drawerOpen, setDrawerOpen] = useState(false);
    const [selected, setSelected] = useState(null);
    const [details, setDetails] = useState({
        objectives: [], selfAssessments: [], managerReviews: [], scores: [], attendance: [],
    });
    const [loadingDetails, setLoadingDetails] = useState(false);
    const [detailsErr, setDetailsErr] = useState("");

    // --- helpers to normalize attendance totals from any shape ---
    function normalizeAttendance(raw, fallbackCounts) {
        if (raw && !Array.isArray(raw) && typeof raw === "object") {
            return {
                Present: num(raw.Present ?? raw.present ?? raw.present_count),
                Remote: num(raw.Remote ?? raw.remote ?? raw.remote_count),
                PTO: num(raw.PTO ?? raw.pto ?? raw.pto_count),
                Sick: num(raw.Sick ?? raw.sick ?? raw.sick_count),
                Absent: num(raw.Absent ?? raw.absent ?? raw.absent_count),
            };
        }
        if (Array.isArray(raw) && raw.length && ("present" in raw[0] || "Present" in raw[0])) {
            const totals = { Present: 0, Remote: 0, PTO: 0, Sick: 0, Absent: 0 };
            raw.forEach(r => {
                totals.Present += num(r.present ?? r.Present);
                totals.Remote += num(r.remote ?? r.Remote);
                totals.PTO += num(r.pto ?? r.PTO);
                totals.Sick += num(r.sick ?? r.Sick);
                totals.Absent += num(r.absent ?? r.Absent);
            });
            return totals;
        }
        if (Array.isArray(raw)) {
            const counts = { Present: 0, Remote: 0, PTO: 0, Sick: 0, Absent: 0 };
            raw.forEach((r) => {
                const name = (r.name ?? r.status ?? r.type ?? "").toString().toLowerCase();
                const val = num(r.value ?? r.count ?? r.total);
                if (name.includes("remote")) counts.Remote += val;
                else if (name.includes("pto") || name.includes("leave")) counts.PTO += val;
                else if (name.includes("sick")) counts.Sick += val;
                else if (name.includes("present")) counts.Present += val;
                else counts.Absent += val;
            });
            return counts;
        }
        return fallbackCounts || { Present: 0, Remote: 0, PTO: 0, Sick: 0, Absent: 0 };
    }

    async function loadList() {
        setLoading(true); setErr("");
        const q = { ...applied };

        try {
            const [
                s, d, r,
                gaps, objStat, align,
                attDaily, attTotalsMaybe, bubbles,
            ] = await Promise.all([
                apiGet("/api/v1/performance/summary", q).catch(() => null),
                apiGet("/api/v1/performance/distribution", q).catch(() => []),
                apiGet("/api/v1/performance/reviews", { ...q, page: 1, size: 160 }).catch(() => []),

                apiGet("/api/v1/performance/skills/gaps", q).catch(() => []),
                apiGet("/api/v1/performance/objectives/status", q).catch(() => []),
                apiGet("/api/v1/performance/alignment", q).catch(() => []),

                apiGet("/api/v1/attendance/summary", { ...q, group: "day" }).catch(() => []),
                apiGet("/api/v1/attendance/summary", q).catch(() => ({})),
                apiGet("/api/v1/performance/manager/bubbles", q).catch(() => []),
            ]);

            setSummary(s ? parseSummary(s) : null);
            setDistribution(parseDistribution(d || []));
            const parsedReviews = parseReviews(r || []);
            setReviews(parsedReviews);

            setSkillsGaps(coalesceArray(gaps));
            setObjStatus(coalesceArray(objStat).map((x, i) => ({
                role: str(x.group_key || x.role || "All"),
                count: num(x.count),
                id: i + 1,
            })));
            setAlignRows(coalesceArray(align));

            const normalized = normalizeAttendance(attDaily && attDaily.items ? attDaily.items : attDaily, attTotalsMaybe);
            setAttendanceSummary(normalized);

            setMgrBubbles(coalesceArray(bubbles));

            const deptSet = new Set(
                parsedReviews.map(x => (x.department || "").trim()).filter(Boolean)
            );
            setDeptCount(deptSet.size);
        } catch (e) {
            console.error(e);
            setErr(e.message || String(e));
            setSummary(null); setDistribution([]); setReviews([]);
            setSkillsGaps([]); setObjStatus([]); setAlignRows([]);
            setAttendanceSummary(null); setMgrBubbles([]);
            setDeptCount(0);
        } finally {
            setLoading(false);
        }
    }

    // Drawer details loader
    async function loadDetails(employee_id) {
        if (!employee_id) {
            setDetails({ objectives: [], selfAssessments: [], managerReviews: [], scores: [], attendance: [] });
            return;
        }
        setLoadingDetails(true); setDetailsErr("");
        try {
            const combo = await apiGet(`/api/v1/performance/employee/${employee_id}/review-details`).catch(() => null);
            const today = new Date().toISOString().slice(0, 10);
            const from = new Date(Date.now() - 29 * 24 * 3600 * 1000).toISOString().slice(0, 10);
            const attendancePromise =
                apiGet(`/api/v1/attendance/employee/${employee_id}`, { from, to: today }).catch(() =>
                    apiGet(`/api/v1/attendance`, { employee_id, from, to: today }).catch(() => [])
                );

            if (combo && typeof combo === "object") {
                const attendance = parseAttendance(await attendancePromise);
                setDetails({
                    objectives: parseObjectives(combo.objectives),
                    selfAssessments: parseSelfAssess(combo.selfAssessments ?? combo.self_assessments),
                    managerReviews: parseMgrReviews(combo.managerReviews ?? combo.manager_reviews),
                    scores: parseScores(combo.scores ?? combo.pastScores ?? combo.performanceScores),
                    attendance,
                });
            } else {
                const [objs, self, mgr, sc, att] = await Promise.all([
                    apiGet(`/api/v1/employees/${employee_id}/objectives`).catch(() => []),
                    apiGet(`/api/v1/employees/${employee_id}/self-assessments`).catch(() => []),
                    apiGet(`/api/v1/manager-reviews`, { employee_id }).catch(() => []),
                    apiGet(`/api/v1/employees/${employee_id}/performance-scores`).catch(() => []),
                    attendancePromise,
                ]);
                setDetails({
                    objectives: parseObjectives(objs),
                    selfAssessments: parseSelfAssess(self),
                    managerReviews: parseMgrReviews(mgr),
                    scores: parseScores(sc),
                    attendance: parseAttendance(att),
                });
            }
        } catch (e) {
            console.error(e);
            setDetailsErr(e.message || String(e));
            setDetails({ objectives: [], selfAssessments: [], managerReviews: [], scores: [], attendance: [] });
        } finally { setLoadingDetails(false); }
    }

    // KPIs
    const [deptCount, setDeptCount] = useState(0);

    useEffect(() => { loadList(); }, [applied]);

    /* ------------ Derivations for visuals ------------ */

    // 1) Top Skill Gaps
    const topSkillGaps = useMemo(() => {
        const arr = (skillsGaps || []).map(g => ({ skill: str(g.skill), gap: num(g.gap), count: num(g.count) }));
        return arr.sort((a, b) => b.gap - a.gap).slice(0, 8);
    }, [skillsGaps]);

    // 2) Objectives by Role (bubble)
    const objectivesByRole = useMemo(() => {
        return (objStatus || []).map((r, i) => ({
            role: r.role,
            x: num(r.count),
            y: i + 1,
            z: Math.max(40, Math.min(300, r.count * 30)),
        }));
    }, [objStatus]);

    // 2b) TOTAL OBJS KPI
    const totalObjectives = useMemo(
        () => (objStatus || []).reduce((sum, r) => sum + (Number(r.count) || 0), 0),
        [objStatus]
    );

    // 3) Alignment Trend
    const alignTrend = useMemo(() => {
        const byMonth = new Map();

        const pickNum = (...vals) => {
            for (const v of vals) {
                const n = Number(v);
                if (Number.isFinite(n)) return n;
            }
            return NaN;
        };

        (alignRows || []).forEach(r => {
            let month =
                r.month ??
                r.period ??
                r.ym ??
                (r.review_date || r.date || "").toString().slice(0, 7);
            if (!month && (r.year || r.y)) {
                const y = String(r.year ?? r.y);
                const m = String(r.month ?? r.m ?? 1).padStart(2, "0");
                month = `${y}-${m}`;
            }
            if (!month) return;

            const selfVal = pickNum(
                r.self, r.self_score, r.selfRating, r.self_rating, r.avg_self, r.average_self
            );
            const mgrVal = pickNum(
                r.manager, r.manager_score, r.managerRating, r.manager_rating, r.avg_manager, r.average_manager, r.mgr, r.avg_mgr
            );

            const ex = byMonth.get(month) || { sSum: 0, sN: 0, mSum: 0, mN: 0 };
            if (Number.isFinite(selfVal)) { ex.sSum += selfVal; ex.sN++; }
            if (Number.isFinite(mgrVal)) { ex.mSum += mgrVal; ex.mN++; }
            byMonth.set(month, ex);
        });

        const out = Array.from(byMonth.entries()).map(([month, v]) => {
            const self = v.sN ? v.sSum / v.sN : null;
            const manager = v.mN ? v.mSum / v.mN : null;
            const gap = (self != null && manager != null) ? Math.abs(self - manager) : null;
            return { month, self, manager, gap };
        }).sort((a, b) => a.month.localeCompare(b.month));

        return out;
    }, [alignRows]);

    // 4) Attendance breakdown (pie + list)
    const attendancePie = useMemo(() => {
        const counts = attendanceSummary || {};
        const list = [
            { name: "Absent", value: num(counts.Absent ?? counts.absent) },
            { name: "PTO", value: num(counts.PTO ?? counts.pto) },
            { name: "Present", value: num(counts.Present ?? counts.present) },
            { name: "Remote", value: num(counts.Remote ?? counts.remote) },
            { name: "Sick", value: num(counts.Sick ?? counts.sick) },
        ];
        const total = list.reduce((s, x) => s + (Number.isFinite(x.value) ? x.value : 0), 0);
        if (total === 0) return [{ name: "No data", value: 1, _empty: true }];
        return list.filter(x => x.value > 0);
    }, [attendanceSummary]);

    // 5) High-score Reviews by Manager (≥ 8.0)
    const highByManager = useMemo(() => {
        const rows = (mgrBubbles || []).map(m => {
            const name = str(m.manager || m.manager_name || "");
            const n = num(m.team || m.team_size || 0);
            const pct = num(m.highPct || m.high_pct || 0);
            return { name, value: Math.round(n * (pct / 100)) };
        }).filter(x => x.value > 0);
        return rows.sort((a, b) => b.value - a.value).slice(0, 10);
    }, [mgrBubbles]);

    // Colors
    const BUCKET_COLORS = ["#42A5F5", "#FFA726", "#9CCC65", "#AB47BC", "#26C6DA", "#EF5350", "#FFCA28", "#66BB6A"];
    const PIE_COLORS = ["#1976d2", "#7C4DFF", "#26A69A", "#FF7043", "#9CCC65", "#29B6F6", "#AB47BC", "#FFCA28", "#66BB6A", "#EF5350"];

    /* ------------ Grid columns ------------ */
    const gridRows = useMemo(() => (Array.isArray(reviews) ? reviews : []), [reviews]);
    const columns = [
        { field: "employee", headerName: "Employee", flex: 1, minWidth: 180 },
        { field: "role", headerName: "Role", flex: 1, minWidth: 140 },
        { field: "manager", headerName: "Manager", flex: 1, minWidth: 160 },
        {
            field: "score", headerName: "Score", width: 110,
            renderCell: ({ value }) => {
                const v = typeof value === "number" ? value : Number(value ?? 0);
                return <Chip label={Number.isFinite(v) ? v.toFixed(2) : String(value ?? "")}
                    color={v >= 8 ? "success" : v >= 6 ? "primary" : "default"} size="small" />;
            },
        },
        {
            field: "status", headerName: "Status", width: 130,
            renderCell: ({ value }) => {
                const label = String(value ?? "");
                const color = label === "Submitted" ? "success" : label === "Pending" ? "warning" : "default";
                return <Chip label={label || "—"} color={color} variant="outlined" size="small" />;
            },
        },
    ];

    return (
        <Container maxWidth="xl" sx={{ px: { xs: 1, sm: 2 } }}>
            {/* KPIs + Filters (sizes unchanged) */}
            <Stack direction={{ xs: "column-reverse", md: "row" }} spacing={2} sx={{ mb: 2 }} alignItems="stretch">
                <Box sx={{ flex: "1 1 auto" }}>
                    <Card sx={{ height: 110, width: 780 }}>
                        <CardContent sx={{ py: 1.25 }}>
                            <Grid container spacing={2}>
                                <Grid xs={12} sm={6} md={3}>
                                    <KPICard icon={<AssessmentIcon />} label="EMPLOYEES REVIEWED"
                                        value={summary?.employeesReviewed ?? 0} color="#1976d2" />
                                </Grid>
                                <Grid xs={12} sm={6} md={3}>
                                    <KPICard icon={<TrendingUpIcon />} label="AVG SCORE"
                                        value={summary?.avgScore != null ? summary.avgScore.toFixed(2) : "—"} color="#26A69A" />
                                </Grid>
                                <Grid xs={12} sm={6} md={3}>
                                    <KPICard icon={<ApartmentIcon />} label="DEPTS." value={deptCount} color="#7B1FA2" />
                                </Grid>
                                <Grid xs={12} sm={6} md={3}>
                                    <KPICard icon={<TaskAltIcon />} label="TOTAL OBJS." value={totalObjectives} color="#FF7043" />
                                </Grid>
                            </Grid>
                        </CardContent>
                    </Card>
                </Box>

                <Box sx={{ minWidth: { md: 630 }, width: { md: 420 } }}>
                    <FiltersCard
                        filters={filters}
                        setFilters={setFilters}
                        loading={loading}
                        onApply={() => setApplied(filters)}
                    />
                    {err ? <Typography variant="caption" color="error" sx={{ mt: 1, display: "block" }}>{err}</Typography> : null}
                </Box>
            </Stack>

            {/* ======= TOP: Graph · Graph · Graph ======= */}
            <Grid container spacing={2} sx={{ mb: 2 }}>
                {/* Top Skill Gaps */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 360, width: 450 }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>Top Skill Gaps</Typography>
                            <ResponsiveContainer width="90%" height="90%">
                                <BarChart
                                    data={[...topSkillGaps].reverse()}
                                    layout="vertical"
                                    margin={{ top: 8, right: 10, left: 70, bottom: 8 }}
                                >
                                    <CartesianGrid strokeDasharray="3 3" />
                                    <XAxis type="number" />
                                    <YAxis type="category" dataKey="skill" width={1} />
                                    <RechartsTooltip />
                                    <Bar dataKey="gap" radius={[0, 8, 8, 0]}>
                                        {topSkillGaps.slice().reverse().map((_, i) => (
                                            <Cell key={i} fill={BUCKET_COLORS[i % BUCKET_COLORS.length]} />
                                        ))}
                                        <LabelList dataKey="gap" position="right" formatter={(v) => v.toFixed(2)} />
                                    </Bar>
                                </BarChart>
                            </ResponsiveContainer>
                            {!topSkillGaps.length && <Typography variant="body2" color="text.secondary">No data</Typography>}
                        </CardContent>
                    </Card>
                </Grid>

                {/* Rating Distribution */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 360, width: 440 }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>Rating Distribution</Typography>
                            <ResponsiveContainer width="100%" height="85%">
                                <BarChart data={distribution} margin={{ top: 8, right: 12, left: 12, bottom: 16 }}>
                                    <CartesianGrid strokeDasharray="3 3" />
                                    <XAxis dataKey="bucket" />
                                    <YAxis allowDecimals={false} />
                                    <RechartsTooltip />
                                    <Bar dataKey="count" radius={[6, 6, 0, 0]}>
                                        {distribution.map((_, i) => <Cell key={i} fill={BUCKET_COLORS[i % BUCKET_COLORS.length]} />)}
                                    </Bar>
                                </BarChart>
                            </ResponsiveContainer>
                            {!distribution.length && <Typography variant="body2" color="text.secondary">No data</Typography>}
                        </CardContent>
                    </Card>
                </Grid>

                {/* Objectives by Role */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 360, width: 480 }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>Objectives by Role</Typography>
                            <ResponsiveContainer width="100%" height="85%">
                                <ScatterChart margin={{ top: 8, right: 50, left: 70, bottom: 20 }}>
                                    <CartesianGrid strokeDasharray="3 3" />
                                    <XAxis type="number" dataKey="x" name="Objectives" />
                                    <YAxis type="category" dataKey="role" name="Role" width={1} />
                                    <ZAxis type="number" dataKey="z" range={[60, 320]} />
                                    <RechartsTooltip formatter={(val, n) => [n === "x" ? val : val, n === "x" ? "Objectives" : n]} />
                                    <Scatter data={objectivesByRole} name="Roles">
                                        {objectivesByRole.map((_, i) => <Cell key={i} fill={PIE_COLORS[i % PIE_COLORS.length]} />)}
                                    </Scatter>
                                </ScatterChart>
                            </ResponsiveContainer>
                            {!objectivesByRole.length && <Typography variant="body2" color="text.secondary">No data</Typography>}
                        </CardContent>
                    </Card>
                </Grid>
            </Grid>

            {/* ======= MIDDLE: Graph · Pie · Graph ======= */}
            <Grid container spacing={2} sx={{ mb: 2 }}>
                {/* Alignment Trend — gap, manager, self */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 360, width: 450 }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>Self vs Manager Alignment Trend</Typography>
                            <ResponsiveContainer width="100%" height="85%">
                                <LineChart data={alignTrend}>
                                    <CartesianGrid strokeDasharray="3 3" />
                                    <XAxis dataKey="month" />
                                    <YAxis domain={[0, 10]} />
                                    <RechartsTooltip />
                                    <Line type="monotone" dataKey="gap" name="gap" stroke="#7C4DFF" strokeWidth={2} dot activeDot={{ r: 4 }} isAnimationActive={false} />
                                    <Line type="monotone" dataKey="manager" name="manager" stroke="#EF5350" strokeWidth={2} dot isAnimationActive={false} />
                                    <Line type="monotone" dataKey="self" name="self" stroke="#1E88E5" strokeWidth={2} dot isAnimationActive={false} />
                                </LineChart>
                            </ResponsiveContainer>
                            {!alignTrend.length && <Typography variant="body2" color="text.secondary">No data</Typography>}
                        </CardContent>
                    </Card>
                </Grid>

                {/* Attendance Breakdown — pie + side list */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 360, width: 450 }}>
                        <CardContent sx={{ height: 1, display: "flex", gap: 1 }}>
                            <Box sx={{ flex: 1 }}>
                                <Typography variant="subtitle1" sx={{ mb: 1 }}>Attendance Breakdown</Typography>
                                <ResponsiveContainer width="100%" height="80%">
                                    <PieChart>
                                        <Pie
                                            data={attendancePie}
                                            dataKey="value"
                                            nameKey="name"
                                            innerRadius={55}
                                            outerRadius={85}
                                            paddingAngle={2}
                                            isAnimationActive={false}
                                        >
                                            {attendancePie.map((e, i) => (
                                                <Cell
                                                    key={e.name}
                                                    fill={e._empty ? "#e0e0e0" : PIE_COLORS[i % PIE_COLORS.length]}
                                                />
                                            ))}
                                        </Pie>
                                        <RechartsTooltip />
                                    </PieChart>
                                </ResponsiveContainer>
                                {!attendancePie.length && <Typography variant="body2" color="text.secondary">No data</Typography>}
                            </Box>
                            <Divider flexItem orientation="vertical" />
                            <Box sx={{ width: 180, pl: 1 }}>
                                <Typography variant="subtitle2" sx={{ mb: 1 }}>Status</Typography>
                                <List dense>
                                    {[
                                        { name: "Absent", icon: <EventBusyIcon />, color: PIE_COLORS[0] },
                                        { name: "PTO", icon: <WorkOutlineIcon />, color: PIE_COLORS[1] },
                                        { name: "Present", icon: <AssessmentIcon />, color: PIE_COLORS[2] },
                                        { name: "Remote", icon: <HomeWorkIcon />, color: PIE_COLORS[3] },
                                        { name: "Sick", icon: <SickIcon />, color: PIE_COLORS[4] },
                                    ].map(it => {
                                        const item = attendancePie.find(x => x.name === it.name);
                                        const val = item ? item.value : 0;
                                        return (
                                            <ListItem key={it.name} sx={{ py: 0.25 }}>
                                                <ListItemIcon><Avatar sx={{ bgcolor: it.color, width: 24, height: 24 }} /></ListItemIcon>
                                                <ListItemText primaryTypographyProps={{ fontSize: 13 }} primary={it.name} secondary={val} />
                                            </ListItem>
                                        );
                                    })}
                                </List>
                            </Box>
                        </CardContent>
                    </Card>
                </Grid>

                {/* High-score Reviews by Manager (≥ 8.0) */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 360, width: 450 }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>High-score Reviews by Manager (≥ 8.0)</Typography>
                            <ResponsiveContainer width="100%" height="85%">
                                <BarChart data={highByManager} layout="vertical" margin={{ top: 8, right: 16, left: 80, bottom: 8 }}>
                                    <CartesianGrid strokeDasharray="3 3" />
                                    <XAxis type="number" allowDecimals={false} />
                                    <YAxis type="category" dataKey="name" width={1} />
                                    <RechartsTooltip formatter={(v) => [v, "High-score reviews"]} />
                                    <Bar dataKey="value" name="High-score reviews" fill="#7B1FA2" radius={[0, 6, 6, 0]} barSize={18} />
                                </BarChart>
                            </ResponsiveContainer>
                            {!highByManager.length && <Typography variant="body2" color="text.secondary">No data</Typography>}
                        </CardContent>
                    </Card>
                </Grid>
            </Grid>

            {/* ======= TABLE ======= */}
            <Card>
                <CardContent>
                    <Stack direction="row" alignItems="center" justifyContent="space-between" sx={{ mb: 1 }}>
                        <Typography variant="subtitle1">Reviews</Typography>
                        {err ? <Typography variant="caption" color="error">{err}</Typography> : null}
                    </Stack>
                    <div style={{ height: 560, width: "100%" }}>
                        <DataGrid
                            rows={gridRows}
                            columns={columns}
                            disableRowSelectionOnClick
                            loading={loading}
                            pageSizeOptions={[10, 20, 50]}
                            initialState={{
                                pagination: { paginationModel: { pageSize: 20 } },
                                sorting: { sortModel: [{ field: "score", sort: "desc" }] },
                            }}
                            sx={{
                                "& .MuiDataGrid-columnHeaders": { bgcolor: "#f5f7fb" },
                                "& .MuiDataGrid-row:nth-of-type(odd)": { bgcolor: "#fafafa" },
                            }}
                            onRowClick={(params) => {
                                const employeeId = params.row.employeeId ?? params.row.employee_id;
                                const employeeName = params.row.employee;
                                setSelected({ employeeId, employeeName });
                                setDrawerOpen(true);
                                void loadDetails(employeeId);
                            }}
                        />
                    </div>
                </CardContent>
            </Card>

            <EmployeeReviewDrawer
                open={drawerOpen}
                onClose={() => setDrawerOpen(false)}
                selected={selected}
                data={details}
                loading={loadingDetails}
                error={detailsErr}
            />
        </Container>
    );
}
