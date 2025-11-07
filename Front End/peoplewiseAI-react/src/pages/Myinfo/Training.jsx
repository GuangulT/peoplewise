// src/pages/Myinfo/Training.jsx
import React, { useEffect, useState } from "react";
import { useEmployee } from "../../layout/myinfoLayout.jsx";
import { api } from "../../query/client.js";

const safeArray = (x) => {
    if (Array.isArray(x)) return x;
    if (Array.isArray(x?.data)) return x.data;
    if (Array.isArray(x?.data?.data)) return x.data.data;
    if (Array.isArray(x?.items)) return x.items;
    if (Array.isArray(x?.data?.items)) return x.data.items;
    return [];
};

export default function MyInfoTraining() {
    const { employeeId } = useEmployee();
    const [certs, setCerts] = useState([]);
    const [courses, setCourses] = useState([]);
    const [enrollments, setEnrollments] = useState([]);
    const [err, setErr] = useState(null);

    useEffect(() => {
        let on = true;
        (async () => {
            setErr(null);
            try {
                // certifications list (your sample is paginated under data.items)
                // certification endpoint is registered under /api/v1
                const certRes = await api.get("/api/v1/certifications", { params: { employee_id: employeeId, page: 1, limit: 50 } });
                const certItems = safeArray(certRes?.data);
                // optional training endpoints (wrap in try/catch to avoid failing page)
                let courseItems = [];
                let enrollItems = [];
                try {
                    const c = await api.get("/api/v1/training/courses");
                    courseItems = safeArray(c?.data);
                } catch { }
                try {
                    const e = await api.get(`/api/v1/training/enrollments`, { params: { employee_id: employeeId } });
                    enrollItems = safeArray(e?.data);
                } catch { }

                if (!on) return;
                setCerts(certItems);
                setCourses(courseItems);
                setEnrollments(enrollItems);
            } catch (e) {
                if (on) setErr(e);
            }
        })();
        return () => {
            on = false;
        };
    }, [employeeId]);

    return (
        <section className="space-y-6">
            <h2 className="text-xl font-semibold">Training & Certifications</h2>
            {err && <p className="text-red-600">Error: {String(err.message || err)}</p>}

            <Tile title={`Certifications (${certs.length})`}>
                {certs.length === 0 ? (
                    <Empty label="No certifications" />
                ) : (
                    <ul className="list-disc pl-5 space-y-1">
                        {certs.map((c) => (
                            <li key={c.cert_id}>
                                {c.name} — {c.issuer} — {c.status || "active"}{" "}
                                {c.expires_at ? <em className="text-slate-500">(exp {c.expires_at})</em> : null}
                            </li>
                        ))}
                    </ul>
                )}
            </Tile>

            <Tile title={`Courses (${courses.length})`}>
                {courses.length === 0 ? (
                    <Empty label="No courses" />
                ) : (
                    <ul className="list-disc pl-5 space-y-1">
                        {courses.map((c) => (
                            <li key={c.course_id}>
                                {c.title} {" — "}
                                <strong>{categoryLabel(c.category)}</strong>
                                {" — "}
                                <span>{c.hours ? `${c.hours}h` : ""}</span>
                                {c.cost ? <em className="text-slate-500"> ({c.cost === 0 ? "Free" : `$${c.cost}`})</em> : null}
                            </li>
                        ))}
                    </ul>
                )}
            </Tile>

            <Tile title={`Enrollments (${enrollments.length})`}>
                {enrollments.length === 0 ? (
                    <Empty label="No enrollments" />
                ) : (
                    <ul className="list-disc pl-5 space-y-1">
                        {enrollments.map((e, idx) => (
                            <li key={`${e.course_id}-${e.employee_id}-${idx}`}>
                                {e.title} {" — "}
                                <strong>{categoryLabel(e.category)}</strong>
                                {" — "}
                                <span>{e.result || "enrolled"}</span>
                                {e.enrolled_at ? <em className="text-slate-500"> (enrolled {formatDate(e.enrolled_at)})</em> : null}
                                {e.completed_at ? <em className="text-slate-500"> (completed {formatDate(e.completed_at)})</em> : null}
                            </li>
                        ))}
                    </ul>
                )}
            </Tile>
        </section>
    );
}

function Tile({ title, children }) {
    return (
        <div className="rounded-xl border p-4">
            <h3 className="font-medium mb-2">{title}</h3>
            {children}
        </div>
    );
}
function Empty({ label }) {
    return <p className="text-sm text-slate-500">{label}</p>;
}

function categoryLabel(cat) {
    if (!cat) return "Training";
    const c = String(cat).toLowerCase();
    if (c === "tech" || c === "technology") return "Technical Training";
    if (c === "compliance") return "Compliance Training";
    if (c === "management") return "Management Training";
    // fallback: capitalize
    return cat.charAt(0).toUpperCase() + cat.slice(1);
}

function formatDate(d) {
    // Accept ISO-like strings or Date objects; return YYYY-MM-DD or original
    try {
        if (!d) return "";
        const s = String(d);
        // If it's already YYYY-MM-DD or ISO, short-circuit to first 10 chars
        if (/^\d{4}-\d{2}-\d{2}/.test(s)) return s.slice(0, 10);
        const dt = new Date(s);
        if (isNaN(dt)) return s;
        return dt.toISOString().slice(0, 10);
    } catch {
        return String(d);
    }
}
