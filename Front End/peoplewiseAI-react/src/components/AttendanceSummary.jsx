// src/components/AttendanceSummary.jsx
import React, { useEffect, useState } from "react";
import { Card, Typography, CircularProgress } from "@mui/material";
import {
    PieChart,
    Pie,
    Cell,
    Legend,
    Tooltip,
    ResponsiveContainer,
} from "recharts";
import { fetchAttendanceSummary } from "../query/attendance.js";

const COLORS = {
    present: "#1976d2",
    remote: "#2e7d32",
    sick: "#d32f2f",
    pto: "#f57c00",
    absent: "#616161",
};

export default function AttendanceSummary({ from, to, dept, embed }) {
    const [data, setData] = useState([]);
    const [loading, setLoading] = useState(false);
    const [err, setErr] = useState("");

    useEffect(() => {
        const run = async () => {
            setLoading(true);
            setErr("");
            try {
                const rows = await fetchAttendanceSummary({ from, to, dept, group: "day" });

                // Aggregate totals across all periods
                const totals = rows.reduce(
                    (acc, r) => {
                        for (const k of ["present", "remote", "sick", "pto", "absent"]) {
                            acc[k] += Number(r[k] || 0);
                        }
                        return acc;
                    },
                    { present: 0, remote: 0, sick: 0, pto: 0, absent: 0 }
                );

                // Convert to Recharts-friendly data
                const formatted = Object.entries(totals)
                    .filter(([, v]) => v > 0)
                    .map(([k, v]) => ({ name: k.charAt(0).toUpperCase() + k.slice(1), value: v }));

                setData(formatted);
            } catch (e) {
                setErr(e.message || "Failed to load attendance summary");
                setData([]);
            } finally {
                setLoading(false);
            }
        };
        run();
    }, [from, to, dept]);

    return (
        <Card
            sx={{
                p: 2,
                height: embed ? "100%" : 380,
                display: "flex",
                flexDirection: "column",
            }}
        >
            <Typography variant="subtitle1" sx={{ mb: 1 }}>
                Attendance Breakdown
            </Typography>

            {loading ? (
                <CircularProgress size={24} />
            ) : err ? (
                <Typography color="error">{err}</Typography>
            ) : data.length === 0 ? (
                <Typography color="text.secondary">No attendance data available</Typography>
            ) : (
                <ResponsiveContainer width="100%" height={280}>
                    <PieChart>
                        <Pie
                            data={data}
                            dataKey="value"
                            nameKey="name"
                            label
                            outerRadius={100}
                        >
                            {data.map((entry) => (
                                <Cell key={entry.name} fill={COLORS[entry.name.toLowerCase()] || "#ccc"} />
                            ))}
                        </Pie>
                        <Tooltip />
                        <Legend verticalAlign="bottom" height={36} />
                    </PieChart>
                </ResponsiveContainer>
            )}
        </Card>
    );
}

