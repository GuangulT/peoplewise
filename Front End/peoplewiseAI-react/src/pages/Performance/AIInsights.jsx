// src/pages/Performance/AIInsights.jsx
/* eslint-disable react-hooks/exhaustive-deps */
import React, { useMemo, useState } from "react";
import {
    Paper, Stack, Typography, Box, Button, Tooltip,
    TextField, Card, CardContent, MenuItem, Table, TableHead,
    TableBody, TableRow, TableCell
} from "@mui/material";
import SmartToyOutlinedIcon from "@mui/icons-material/SmartToyOutlined";
import MarkdownRenderer from "../../components/Chat/MarkdownRenderer";
import MessageList from "../../components/Chat/MessageList";
import MessageBubble from "../../components/Chat/MessageBubble";
import Spinner from "../../components/Loading/Spinner";
import EmptyState from "../../components/Feedback/EmptyState";
import InlineError from "../../components/Feedback/InlineError";

const API = import.meta.env.VITE_API_URL || "http://127.0.0.1:8000";
const API_KEY = import.meta.env.VITE_AI_API_KEY || "super-secret-ai-key";

/* ---------------- tiny HTTP helper ---------------- */
async function postJson(path, body) {
    const token = localStorage.getItem("access_token");
    const headers = {
        "Content-Type": "application/json",
        ...(token ? { Authorization: `Bearer ${token}` } : {}),
        ...(API_KEY ? { "x-api-key": API_KEY } : {}),
    };
    const res = await fetch(`${API}${path}`, {
        method: "POST",
        headers,
        credentials: "include",
        body: JSON.stringify(body),
    });

    let json = null;
    try { json = await res.json(); } catch { /* noop */ }

    if (!res.ok) {
        const msg =
            (json && (json.detail || json.message || json.error?.message)) ||
            `${res.status} ${res.statusText}`;
        throw new Error(msg);
    }

    if (json && typeof json === "object" && "success" in json) {
        const d = json.data ?? {};
        return { ...d, _answer: pickText(d) };
    }
    return { ...json, _answer: pickText(json) };
}

function pickText(payload) {
    if (!payload) return "";
    if (typeof payload === "string") return payload;

    // arrays: try to extract a useful text from the first meaningful item
    if (Array.isArray(payload)) {
        for (const item of payload) {
            const t = pickText(item);
            if (t) return t;
        }
        // fallback: join primitive elements or stringify objects
        return payload
            .map((p) => (typeof p === "string" ? p : JSON.stringify(p)))
            .filter(Boolean)
            .join("\n\n");
    }

    // handle table-type response
    if (payload.answer && typeof payload.answer === "object" && payload.answer.type === "table") {
        return payload.answer;
    }

    const direct =
        payload.review ??
        payload.feedback ??
        payload.answer ??
        payload.text ??
        payload.summary ??
        payload.narrative ??
        "";
    if (direct) return direct;
    if (payload.data) return pickText(payload.data);
    return "";
}

/* ---------------- parse markdown sections ---------------- */
function useManagerSections(markdown) {
    return useMemo(() => {
        const clean = (markdown || "").trim();
        if (!clean) return null;
        const sections = {};
        const lines = clean.split("\n");
        let current = "Summary";

        const push = (k, line) => {
            sections[k] = sections[k] || [];
            sections[k].push(line);
        };

        const isHeading = (s) =>
            /^#{1,6}\s+/.test(s) ||
            /^\*\*[^*]+\*\*[:：]?\s*$/.test(s) ||
            /^[A-Za-z].+[:：]\s*$/.test(s);

        const normalize = (h) => {
            const t = h
                .replace(/^#{1,6}\s*/, "")
                .replace(/^\*\*|\*\*$/g, "")
                .replace(/[:：]\s*$/, "")
                .trim()
                .toLowerCase();
            if (t.includes("snapshot")) return "Snapshot";
            if (t.includes("strength")) return "Strengths";
            if (t.includes("gap") || t.includes("coach")) return "Gaps & Coaching";
            if (t.includes("90")) return "90-Day Plan";
            if (t.includes("risk")) return "Risk & Readiness";
            if (t.includes("support")) return "Support Needed";
            return h;
        };

        for (const line of lines) {
            if (isHeading(line)) {
                current = normalize(line);
                sections[current] = sections[current] || [];
                continue;
            }
            push(current, line);
        }

        const packed = Object.entries(sections)
            .map(([k, v]) => [k, v.join("\n").trim()])
            .filter(([, v]) => v);
        if (packed.length < 2) return null;

        const order = [
            "Snapshot",
            "Strengths",
            "Gaps & Coaching",
            "90-Day Plan",
            "Risk & Readiness",
            "Support Needed",
        ];
        const map = Object.fromEntries(packed);
        return order.filter((k) => map[k]).map((k) => ({ title: k, body: map[k] }));
    }, [markdown]);
}

/* ---------------- Result layout ---------------- */
function ResultArea({ loading, err, text, model }) {
    if (loading)
        return (
            <Card><CardContent><Spinner label="Thinking…" /></CardContent></Card>
        );

    if (err)
        return (
            <Card><CardContent><InlineError message={err} /></CardContent></Card>
        );

    if (!text)
        return (
            <Card><CardContent>
                <EmptyState title="No AI response" description="Enter input and click Generate." />
            </CardContent></Card>
        );

    // Handle table response
    if (typeof text === "object" && text.type === "table") {
        return (
            <Card>
                <CardContent>
                    <Typography variant="h6" gutterBottom>{text.title}</Typography>
                    <Table size="small">
                        <TableHead>
                            <TableRow>
                                {text.columns.map((col, idx) => (
                                    <TableCell key={idx} sx={{ fontWeight: 600 }}>{col}</TableCell>
                                ))}
                            </TableRow>
                        </TableHead>
                        <TableBody>
                            {text.rows.map((r, i) => (
                                <TableRow key={i}>
                                    {text.columns.map((col, j) => (
                                        <TableCell key={j}>{r[col]}</TableCell>
                                    ))}
                                </TableRow>
                            ))}
                        </TableBody>
                    </Table>
                    {model && (
                        <Typography variant="caption" color="text.secondary">
                            model: {model}
                        </Typography>
                    )}
                </CardContent>
            </Card>
        );
    }

    const sections = useManagerSections(text);
    if (sections)
        return (
            <Stack spacing={2}>
                {sections.map((s, i) => (
                    <Card key={i}>
                        <CardContent>
                            <Typography variant="subtitle1" sx={{ mb: 1, fontWeight: 700 }}>
                                {s.title}
                            </Typography>
                            <MarkdownRenderer text={s.body} />
                        </CardContent>
                    </Card>
                ))}
                {model && (
                    <Typography variant="caption" color="text.secondary">
                        model: {model}
                    </Typography>
                )}
            </Stack>
        );

    return (
        <MessageList>
            <MessageBubble role="assistant" content={text} />
        </MessageList>
    );
}

/* ---------------- Page ---------------- */
export default function AIInsights() {
    const [mode, setMode] = useState("chat");
    const [loading, setLoading] = useState(false);
    const [err, setErr] = useState("");
    const [result, setResult] = useState({ text: "", model: "" });

    const [prompt, setPrompt] = useState("");
    const [employeeId, setEmployeeId] = useState("");
    const [department, setDepartment] = useState("");
    const [tone, setTone] = useState("balanced");
    const [bullets, setBullets] = useState("");
    const [draftEmployeeId, setDraftEmployeeId] = useState("");

    async function run() {
        setLoading(true);
        setErr("");
        setResult({ text: "", model: "" });
        try {
            let data = {};

            if (mode === "employee") {
                if (!employeeId) throw new Error("Employee ID required.");
                data = await postJson("/api/v1/ai/feedback/employee", {
                    employee_id: Number(employeeId),
                    tone,
                    audience: "manager",
                    format: "markdown",
                    use_names: true,
                });
            } else if (mode === "department") {
                if (!department) throw new Error("Department required.");
                data = await postJson("/api/v1/ai/feedback/department", {
                    department,
                    tone,
                    audience: "manager",
                    format: "markdown",
                    use_names: true,
                });
            } else if (mode === "draft") {
                const list = bullets
                    .split("\n")
                    .map((s) => s.replace(/^[-•\s]+/, "").trim())
                    .filter(Boolean);
                if (!list.length) throw new Error("Enter at least one bullet.");
                data = await postJson("/api/v1/ai/draft-review", {
                    employee_id: draftEmployeeId ? Number(draftEmployeeId) : undefined,
                    bullets: list,
                    tone,
                    audience: "manager",
                    use_names: true,
                });
            } else {
                if (!prompt.trim()) throw new Error("Prompt required.");
                data = await postJson("/api/v1/ai/chat", {
                    message: prompt,
                    format: "json",
                });
            }

            setResult({ text: data._answer || "", model: data.model || "" });
        } catch (e) {
            setErr(e.message);
        } finally {
            setLoading(false);
        }
    }

    return (
        <Box>
            {/* Header */}
            <Paper
                elevation={0}
                sx={{
                    mb: 2,
                    p: { xs: 1.5, sm: 2 },
                    borderRadius: 3,
                    background:
                        "linear-gradient(135deg, rgba(25,118,210,0.08) 0%, rgba(25,118,210,0.02) 100%)",
                    border: "1px solid",
                    borderColor: "divider",
                }}
            >
                <Stack direction="row" alignItems="center" spacing={1.5}>
                    <SmartToyOutlinedIcon color="secondary" />
                    <Box>
                        <Typography variant="h5" sx={{ fontWeight: 700, lineHeight: 1 }}>
                            AI Insights
                        </Typography>
                        <Typography variant="body2" color="text.secondary">
                            Generate summaries, feedback, and data results from AI assistant.
                        </Typography>
                    </Box>
                </Stack>
            </Paper>

            {/* Controls */}
            <Card sx={{ mb: 2 }}>
                <CardContent>
                    <Stack spacing={2}>
                        <TextField
                            label="Mode"
                            select
                            size="small"
                            value={mode}
                            onChange={(e) => setMode(e.target.value)}
                            sx={{ width: 220 }}
                        >
                            <MenuItem value="chat">Chat (general Q&A)</MenuItem>
                            <MenuItem value="employee">Employee Feedback</MenuItem>
                            <MenuItem value="department">Department Narrative</MenuItem>
                            <MenuItem value="draft">Draft Review</MenuItem>
                        </TextField>

                        {mode === "chat" && (
                            <TextField
                                label="Prompt"
                                fullWidth
                                multiline
                                minRows={3}
                                value={prompt}
                                onChange={(e) => setPrompt(e.target.value)}
                            />
                        )}

                        {mode === "employee" && (
                            <Stack direction={{ xs: "column", sm: "row" }} spacing={1.5}>
                                <TextField
                                    label="Employee ID"
                                    size="small"
                                    value={employeeId}
                                    onChange={(e) => setEmployeeId(e.target.value)}
                                    sx={{ width: 200 }}
                                />
                                <TextField
                                    label="Tone"
                                    select
                                    size="small"
                                    value={tone}
                                    onChange={(e) => setTone(e.target.value)}
                                    sx={{ width: 160 }}
                                >
                                    <MenuItem value="balanced">balanced</MenuItem>
                                    <MenuItem value="supportive">supportive</MenuItem>
                                    <MenuItem value="direct">direct</MenuItem>
                                </TextField>
                            </Stack>
                        )}

                        {mode === "department" && (
                            <Stack direction={{ xs: "column", sm: "row" }} spacing={1.5}>
                                <TextField
                                    label="Department"
                                    size="small"
                                    value={department}
                                    onChange={(e) => setDepartment(e.target.value)}
                                    sx={{ width: 220 }}
                                />
                                <TextField
                                    label="Tone"
                                    select
                                    size="small"
                                    value={tone}
                                    onChange={(e) => setTone(e.target.value)}
                                    sx={{ width: 160 }}
                                >
                                    <MenuItem value="balanced">balanced</MenuItem>
                                    <MenuItem value="supportive">supportive</MenuItem>
                                    <MenuItem value="direct">direct</MenuItem>
                                </TextField>
                            </Stack>
                        )}

                        {mode === "draft" && (
                            <Stack spacing={1.5}>
                                <Stack direction={{ xs: "column", sm: "row" }} spacing={1.5}>
                                    <TextField
                                        label="Employee ID (optional)"
                                        size="small"
                                        value={draftEmployeeId}
                                        onChange={(e) => setDraftEmployeeId(e.target.value)}
                                        sx={{ width: 220 }}
                                    />
                                    <TextField
                                        label="Tone"
                                        select
                                        size="small"
                                        value={tone}
                                        onChange={(e) => setTone(e.target.value)}
                                        sx={{ width: 160 }}
                                    >
                                        <MenuItem value="balanced">balanced</MenuItem>
                                        <MenuItem value="supportive">supportive</MenuItem>
                                        <MenuItem value="direct">direct</MenuItem>
                                    </TextField>
                                </Stack>
                                <TextField
                                    label="Bullets (one per line)"
                                    fullWidth
                                    multiline
                                    minRows={4}
                                    value={bullets}
                                    onChange={(e) => setBullets(e.target.value)}
                                />
                            </Stack>
                        )}

                        <Tooltip title="Send request to the selected AI endpoint">
                            <span>
                                <Button
                                    variant="contained"
                                    color="secondary"
                                    startIcon={<SmartToyOutlinedIcon />}
                                    onClick={run}
                                    disabled={loading}
                                >
                                    {loading ? "Thinking…" : "Generate"}
                                </Button>
                            </span>
                        </Tooltip>
                        {err && <InlineError message={err} />}
                    </Stack>
                </CardContent>
            </Card>

            {/* Results */}
            <ResultArea
                loading={loading}
                err={err}
                text={result.text}
                model={result.model}
            />
        </Box>
    );
}
