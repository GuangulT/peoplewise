/* eslint-disable react-hooks/exhaustive-deps */
import React, { useEffect, useMemo, useState } from "react";
import {
    Container,
    Card,
    CardContent,
    Typography,
    Box,
    Grid,
    Stack,
    TextField,
    MenuItem,
    Button,
} from "@mui/material";
import {
    ResponsiveContainer,
    PieChart,
    Pie,
    Cell,
    Tooltip,
    Legend,
    BarChart,
    Bar,
    XAxis,
    YAxis,
    CartesianGrid,
    LineChart,
    Line,
    AreaChart,
    Area,
} from "recharts";
import { DataGrid } from "@mui/x-data-grid";
import {
    EmojiEvents,
    Sick,
    LaptopMac,
    PersonOff,
} from "@mui/icons-material";
import { fetchAttendanceSummary } from "../../query/attendance.js";

const COLORS = ["#1976d2", "#757575", "#d32f2f", "#2e7d32", "#f57c00"];
const num = (v) => Number(v ?? 0);

/* KPI Card */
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

/* Filters Card */
function FiltersCard({ filters, setFilters, onApply, loading }) {
    return (
        <Card sx={{ height: 110 }}>
            <CardContent sx={{ py: 1.25 }}>
                <Stack direction={{ xs: "column", sm: "row" }} spacing={1.5} alignItems="center">
                    <TextField
                        label="From"
                        type="date"
                        size="small"
                        value={filters.from}
                        onChange={(e) => setFilters((f) => ({ ...f, from: e.target.value }))}
                        InputLabelProps={{ shrink: true }}
                        sx={{ minWidth: 140 }}
                    />
                    <TextField
                        label="To"
                        type="date"
                        size="small"
                        value={filters.to}
                        onChange={(e) => setFilters((f) => ({ ...f, to: e.target.value }))}
                        InputLabelProps={{ shrink: true }}
                        sx={{ minWidth: 140 }}
                    />
                    <TextField
                        label="Department"
                        select
                        size="small"
                        value={filters.dept}
                        onChange={(e) => setFilters((f) => ({ ...f, dept: e.target.value }))}
                        sx={{ minWidth: 180 }}
                    >
                        <MenuItem value="">All</MenuItem>
                        <MenuItem value="Engineering">Engineering</MenuItem>
                        <MenuItem value="Marketing">Marketing</MenuItem>
                        <MenuItem value="Sales">Sales</MenuItem>
                        <MenuItem value="Support">Support</MenuItem>
                        <MenuItem value="Finance">Finance</MenuItem>
                        <MenuItem value="Human Resources">Human Resources</MenuItem>
                    </TextField>
                    <Button variant="contained" onClick={onApply} disabled={loading} sx={{ minWidth: 100 }}>
                        {loading ? "Loading…" : "APPLY"}
                    </Button>
                </Stack>
            </CardContent>
        </Card>
    );
}

export default function AttendanceCorrelation() {
    const [rows, setRows] = useState([]);
    const [err, setErr] = useState("");
    const [loading, setLoading] = useState(false);
    const [filters, setFilters] = useState({ from: "", to: "", dept: "" });
    const [applied, setApplied] = useState({ from: "", to: "", dept: "" });

    useEffect(() => {
        (async () => {
            setLoading(true);
            try {
                const data = await fetchAttendanceSummary({
                    from: applied.from || undefined,
                    to: applied.to || undefined,
                    dept: applied.dept || undefined,
                    group: "day",
                });
                setRows(Array.isArray(data) ? data : []);
            } catch (e) {
                setErr(e.message || String(e));
                setRows([]);
            } finally {
                setLoading(false);
            }
        })();
    }, [applied]);

    // Totals
    const totals = useMemo(() => {
        const acc = { present: 0, absent: 0, sick: 0, remote: 0, pto: 0 };
        rows.forEach((r) => {
            acc.present += num(r.present);
            acc.absent += num(r.absent);
            acc.sick += num(r.sick);
            acc.remote += num(r.remote);
            acc.pto += num(r.pto);
        });
        return acc;
    }, [rows]);

    // Chart Data
    const pieData = [
        { name: "Present", value: totals.present },
        { name: "Absent", value: totals.absent },
        { name: "Sick", value: totals.sick },
        { name: "Remote", value: totals.remote },
        { name: "PTO", value: totals.pto },
    ];

    const barData = rows.map((r) => ({
        period: r.period,
        Present: num(r.present),
        Absent: num(r.absent),
        Sick: num(r.sick),
        Remote: num(r.remote),
        PTO: num(r.pto),
    }));

    const lineData = barData.slice(-14);
    const areaData = barData.slice(-14);

    const columns = [
        { field: "period", headerName: "Date", width: 140 },
        { field: "present", headerName: "Present", width: 110 },
        { field: "absent", headerName: "Absent", width: 110 },
        { field: "sick", headerName: "Sick", width: 110 },
        { field: "remote", headerName: "Remote", width: 110 },
        { field: "pto", headerName: "PTO", width: 110 },
    ];

    return (
        <Container maxWidth="xl" sx={{ px: { xs: 1, sm: 2 } }}>
            {/* Top row: KPI stack + Filters (same as Summary) */}
            <Stack
                direction={{ xs: "column-reverse", md: "row" }}
                spacing={2}
                sx={{ mb: 2 }}
                alignItems="stretch"
            >
                {/* KPI Cards */}
                <Box sx={{ flex: "1 1 auto" }}>
                    <Card sx={{ height: 110, width: 795 }}>
                        <CardContent sx={{ py: 1.25 }}>
                            <Grid container spacing={2}>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard
                                        icon={<EmojiEvents fontSize="large" />}
                                        label="Total Present"
                                        value={totals.present}
                                        color="#1976d2"
                                    />
                                </Grid>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard
                                        icon={<PersonOff fontSize="large" />}
                                        label="Total Absent"
                                        value={totals.absent}
                                        color="#d32f2f"
                                    />
                                </Grid>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard
                                        icon={<Sick fontSize="large" />}
                                        label="Sick Days"
                                        value={totals.sick}
                                        color="#f57c00"
                                    />
                                </Grid>
                                <Grid item xs={12} sm={6} md={3}>
                                    <KPICard
                                        icon={<LaptopMac fontSize="large" />}
                                        label="Remote Days"
                                        value={totals.remote}
                                        color="#2e7d32"
                                    />
                                </Grid>
                            </Grid>
                        </CardContent>
                    </Card>
                </Box>

                {/* Filters */}
                <Box sx={{ minWidth: { md: 640 }, width: { md: 420 } }}>
                    <FiltersCard
                        filters={filters}
                        setFilters={setFilters}
                        onApply={() => setApplied(filters)}
                        loading={loading}
                    />
                    {err ? (
                        <Typography variant="caption" color="error" sx={{ mt: 1, display: "block" }}>
                            {err}
                        </Typography>
                    ) : null}
                </Box>
            </Stack>

            {/* Charts row 1 */}
            <Grid container spacing={2} sx={{ mb: 2 }}>
                {/* Charts row 2 */}
                <Grid container spacing={2}>
                    {/* Trend: Remote vs Present (Left) */}
                    <Grid item xs={12} md={4}>
                        <Card sx={{ height: 420, width: 460 }}>
                            <CardContent sx={{ height: 1 }}>
                                <Typography variant="subtitle1" sx={{ mb: 1 }}>
                                    Trend: Remote vs. Present
                                </Typography>
                                <Box sx={{ width: "100%", height: "85%" }}>
                                    <ResponsiveContainer width="100%" height="100%">
                                        <LineChart data={lineData}>
                                            <CartesianGrid strokeDasharray="3 3" />
                                            <XAxis dataKey="period" />
                                            <YAxis />
                                            <Tooltip />
                                            <Line type="monotone" dataKey="Present" stroke="#1976d2" strokeWidth={2} />
                                            <Line type="monotone" dataKey="Remote" stroke="#2e7d32" strokeWidth={2} />
                                        </LineChart>
                                    </ResponsiveContainer>
                                </Box>
                            </CardContent>
                        </Card>
                    </Grid>

                    {/* Attendance Breakdown (Middle) */}
                    <Grid item xs={12} md={4}>
                        <Card sx={{ height: 420, width: 460 }}>
                            <CardContent sx={{ height: 1 }}>
                                <Typography variant="subtitle1" sx={{ mb: 1 }}>
                                    Attendance Breakdown
                                </Typography>
                                <Box sx={{ width: "100%", height: "85%" }}>
                                    <ResponsiveContainer width="100%" height="100%">
                                        <PieChart>
                                            <Pie
                                                data={pieData}
                                                dataKey="value"
                                                nameKey="name"
                                                innerRadius={70}
                                                outerRadius={100}
                                                paddingAngle={2}
                                                isAnimationActive={false}
                                            >
                                                {pieData.map((entry, i) => (
                                                    <Cell key={entry.name} fill={COLORS[i % COLORS.length]} />
                                                ))}
                                            </Pie>
                                            <Legend verticalAlign="bottom" height={28} />
                                            <Tooltip formatter={(v, n) => [v, n]} />
                                        </PieChart>
                                    </ResponsiveContainer>
                                </Box>
                            </CardContent>
                        </Card>
                    </Grid>

                    {/* Sick + PTO Trend (Right) */}
                    <Grid item xs={12} md={4}>
                        <Card sx={{ height: 420, width: 455 }}>
                            <CardContent sx={{ height: 1 }}>
                                <Typography variant="subtitle1" sx={{ mb: 1 }}>
                                    Sick + PTO Trend
                                </Typography>
                                <Box sx={{ width: "100%", height: "85%" }}>
                                    <ResponsiveContainer width="100%" height="100%">
                                        <AreaChart data={areaData}>
                                            <defs>
                                                <linearGradient id="colorSick" x1="0" y1="0" x2="0" y2="1">
                                                    <stop offset="5%" stopColor="#f57c00" stopOpacity={0.8} />
                                                    <stop offset="95%" stopColor="#f57c00" stopOpacity={0.1} />
                                                </linearGradient>
                                                <linearGradient id="colorPto" x1="0" y1="0" x2="0" y2="1">
                                                    <stop offset="5%" stopColor="#757575" stopOpacity={0.8} />
                                                    <stop offset="95%" stopColor="#757575" stopOpacity={0.1} />
                                                </linearGradient>
                                            </defs>
                                            <CartesianGrid strokeDasharray="3 3" />
                                            <XAxis dataKey="period" />
                                            <YAxis />
                                            <Tooltip />
                                            <Area
                                                type="monotone"
                                                dataKey="Sick"
                                                stroke="#f57c00"
                                                fill="url(#colorSick)"
                                            />
                                            <Area
                                                type="monotone"
                                                dataKey="PTO"
                                                stroke="#757575"
                                                fill="url(#colorPto)"
                                            />
                                        </AreaChart>
                                    </ResponsiveContainer>
                                </Box>
                            </CardContent>
                        </Card>
                    </Grid>
                </Grid>
                {/* Daily Attendance Bar */}
                <Grid item xs={12} md={4}>
                    <Card sx={{ height: 420, width: 610 }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>
                                Daily Attendance (Bar)
                            </Typography>
                            <Box sx={{ width: "100%", height: "90%" }}>
                                <ResponsiveContainer width="100%" height="100%">
                                    <BarChart data={barData}>
                                        <CartesianGrid strokeDasharray="3 3" />
                                        <XAxis dataKey="period" />
                                        <YAxis />
                                        <Tooltip />
                                        <Bar dataKey="Present" stackId="a" fill="#1976d2" />
                                        <Bar dataKey="Absent" stackId="a" fill="#d32f2f" />
                                        <Bar dataKey="Sick" stackId="a" fill="#f57c00" />
                                        <Bar dataKey="Remote" stackId="a" fill="#2e7d32" />
                                        <Bar dataKey="PTO" stackId="a" fill="#757575" />
                                    </BarChart>
                                </ResponsiveContainer>
                            </Box>
                        </CardContent>
                    </Card>
                </Grid>

                {/* Table on right */}
                <Grid item xs={12} md={8}>
                    <Card sx={{ height: 420, width: 780 }}>
                        <CardContent sx={{ height: 1 }}>
                            <Typography variant="subtitle1" sx={{ mb: 1 }}>
                                Attendance Table
                            </Typography>
                            <div style={{ height: 340, width: "100%" }}>
                                <DataGrid
                                    rows={rows.map((r, i) => ({ id: i + 1, ...r }))}
                                    columns={columns}
                                    disableRowSelectionOnClick
                                    loading={loading}
                                    pageSizeOptions={[5, 10, 25]}
                                    initialState={{
                                        pagination: { paginationModel: { pageSize: 10 } },
                                    }}
                                />
                            </div>
                        </CardContent>
                    </Card>
                </Grid>
            </Grid>

        </Container>
    );
}
