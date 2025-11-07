// src/pages/Myinfo/Performance.jsx
import React, { useEffect, useState } from "react";
import { useEmployee } from "../../layout/myinfoLayout.jsx";

const API = import.meta.env.VITE_API_URL || "http://localhost:8000";

// tiny UI helpers
const Loading = () => <p>Loading…</p>;
const Field = ({ label, value }) => (
    <div className="flex items-start gap-2">
        <span className="text-slate-500 w-32 shrink-0">{label}</span>
        <span className="text-slate-800">{value ?? "—"}</span>
    </div>
);

// safe array extractor for varied API shapes
const arr = (x) =>
    Array.isArray(x) ? x
        : Array.isArray(x?.items) ? x.items
            : Array.isArray(x?.data?.items) ? x.data.items
                : Array.isArray(x?.data) ? x.data
                    : [];

export default function PerformancePage() {
    const { employeeId } = useEmployee();

    const [scores, setScores] = useState([]);           // [{year, score}]
    const [objectives, setObjectives] = useState([]);   // [{text, due_date} | your shape]
    const [selfAssessments, setSelfAssessments] = useState([]); // [{objective, rating, date}]
    const [managerReviews, setManagerReviews] = useState([]);   // [{objective, rating, date}]
    const [loading, setLoading] = useState(true);
    const [err, setErr] = useState(null);

    useEffect(() => {
        if (!employeeId) {
            setErr(new Error("Employee ID not available."));
            setLoading(false);
            return;
        }

        let on = true;

        (async () => {
            setLoading(true);
            setErr(null);
            try {
                // 1) Try the primary endpoint
                let primaryOk = false;
                try {
                    const r = await fetch(`${API}/api/v1/employees/${employeeId}/performance-scores`, {
                        headers: { Accept: "application/json" },
                        credentials: "include",
                    });
                    if (r.ok) {
                        const j = await r.json().catch(() => ({}));
                        const list = arr(j) || j?.scores || [];
                        if (on) setScores(list);
                        primaryOk = true;
                    } else {
                        // keep going; we’ll try fallback
                    }
                } catch {
                    // swallow network error; try fallback
                }

                // 2) Fallback: review-details (your swagger shows this works)
                const r2 = await fetch(`${API}/api/v1/performance/employee/${employeeId}/review-details`, {
                    headers: { Accept: "application/json" },
                    credentials: "include",
                });

                if (r2.ok) {
                    const d = await r2.json().catch(() => ({}));
                    if (!on) return;

                    // shapes from your sample:
                    // {
                    //   objectives: [{ text, due_date }],
                    //   selfAssessments: [{ objective, rating, date }],
                    //   managerReviews: [{ objective, rating, date }],
                    //   scores: [{ year, score }]
                    // }
                    setObjectives(arr(d?.objectives));
                    setSelfAssessments(arr(d?.selfAssessments));
                    setManagerReviews(arr(d?.managerReviews));

                    // Only overwrite scores if primary failed or returned nothing
                    const fallbackScores = arr(d?.scores);
                    if (!primaryOk || (Array.isArray(scores) && scores.length === 0)) {
                        setScores(fallbackScores);
                    }
                } else if (!primaryOk) {
                    // neither endpoint worked
                    const text = await r2.text().catch(() => "");
                    throw new Error(
                        `Performance data unavailable (details endpoint HTTP ${r2.status}) ${text ? `- ${text.slice(0, 200)}` : ""}`
                    );
                }
            } catch (e) {
                if (on) setErr(e);
            } finally {
                if (on) setLoading(false);
            }
        })();

        return () => { on = false; };
    }, [employeeId]);

    if (loading) return <Loading />;

    return (
        <section className="space-y-8">
            <header>
                <h2 className="text-xl font-semibold">Performance</h2>
                {err && <p className="mt-2 text-red-600">Error: {String(err.message || err)}</p>}
            </header>

            {/* Scores */}
            <div className="rounded-xl border p-4">
                <h3 className="font-medium mb-3">Scores</h3>
                {scores?.length ? (
                    <ul className="list-disc pl-5 space-y-1">
                        {scores.map((s, i) => (
                            <li key={s.year ?? i}>
                                <strong>{s.year ?? "Year"}</strong>: {s.score ?? "—"}
                            </li>
                        ))}
                    </ul>
                ) : (
                    <p className="text-sm text-slate-500">No scores available.</p>
                )}
            </div>

            {/* Objectives */}
            <div className="rounded-xl border p-4">
                <h3 className="font-medium mb-3">Objectives</h3>
                {objectives?.length ? (
                    <ul className="list-disc pl-5 space-y-2">
                        {objectives.map((o, i) => (
                            <li key={o.objective_id ?? o.id ?? i}>
                                <div className="space-y-1">
                                    <Field label="Objective" value={o.text ?? o.objective ?? "—"} />
                                    <Field label="Due" value={o.due_date ?? o.dueDate ?? "—"} />
                                </div>
                            </li>
                        ))}
                    </ul>
                ) : (
                    <p className="text-sm text-slate-500">No objectives yet.</p>
                )}
            </div>

            {/* Self Assessments */}
            <div className="rounded-xl border p-4">
                <h3 className="font-medium mb-3">Self Assessments</h3>
                {selfAssessments?.length ? (
                    <ul className="list-disc pl-5 space-y-2">
                        {selfAssessments.map((sa, i) => (
                            <li key={sa.assessment_id ?? i}>
                                <div className="space-y-1">
                                    <Field label="Objective" value={sa.objective ?? "—"} />
                                    <Field label="Rating" value={sa.rating ?? "—"} />
                                    <Field label="Date" value={sa.date ?? "—"} />
                                </div>
                            </li>
                        ))}
                    </ul>
                ) : (
                    <p className="text-sm text-slate-500">No self assessments.</p>
                )}
            </div>

            {/* Manager Reviews */}
            <div className="rounded-xl border p-4">
                <h3 className="font-medium mb-3">Manager Reviews</h3>
                {managerReviews?.length ? (
                    <ul className="list-disc pl-5 space-y-2">
                        {managerReviews.map((mr, i) => (
                            <li key={mr.review_id ?? i}>
                                <div className="space-y-1">
                                    <Field label="Objective" value={mr.objective ?? "—"} />
                                    <Field label="Rating" value={mr.rating ?? "—"} />
                                    <Field label="Date" value={mr.date ?? "—"} />
                                </div>
                            </li>
                        ))}
                    </ul>
                ) : (
                    <p className="text-sm text-slate-500">No manager reviews.</p>
                )}
            </div>
        </section>
    );
}
