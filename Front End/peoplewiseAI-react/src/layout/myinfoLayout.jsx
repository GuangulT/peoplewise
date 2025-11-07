// src/layout/myinfoLayout.jsx
import React, { createContext, useContext, useEffect, useMemo, useState } from "react";
import { NavLink, Outlet, useLocation, useNavigate } from "react-router-dom";
import SectionHeader from "./SectionHeader";
import { Mail, Phone, MapPin, Building2, CalendarDays, Briefcase, Users } from "lucide-react";
import { getMe } from "../query/users.js";
import { getEmployee } from "../query/employees.js";

const LoadingPulse = ({ className = "" }) => (
    <div className={`animate-pulse rounded bg-slate-200 ${className}`} />
);

// ---- Context
const EmployeeContext = createContext(null);
export const useEmployee = () => useContext(EmployeeContext);

// ---- Helpers
const normalizeEmployee = (raw) => {
    // many APIs return {data:{...}} or direct object
    const p = raw?.data ?? raw ?? {};
    // department can be string, id, or {department_id, dept_name}
    let dept =
        typeof p.department === "string"
            ? p.department
            : typeof p.department_name === "string"
                ? p.department_name
                : typeof p.dept === "string"
                    ? p.dept
                    : p.department?.dept_name || p.department?.name || p.dept_name || "";

    return {
        id: p.employee_id ?? p.id,
        full_name: p.full_name || p.name || [p.first_name, p.last_name].filter(Boolean).join(" "),
        role: p.title || p.job_title || "",
        dept,
        email: p.work_email || p.email || "",
        phone: p.work_phone || p.phone || "",
        locationTxt: p.location || p.city_state || "",
        hireDate: p.hire_date || p.start_date || "",
        status: p.employment_status || "",
        manager: p.manager_name || p.manager || "",
        avatarUrl: p.avatar_url || "",
    };
};

export default function MyInfoLayout() {
    const [employeeId, setEmployeeId] = useState(null);
    const [employee, setEmployee] = useState(null);
    const [loading, setLoading] = useState(true);
    const [err, setErr] = useState(null);

    const navigate = useNavigate();
    const location = useLocation();

    // Resolve current user -> employee_id then load profile
    useEffect(() => {
        let on = true;
        (async () => {
            setLoading(true);
            setErr(null);
            try {
                const me = await getMe();
                const eid = me?.employee_id ?? me?.data?.employee_id;
                if (!eid) throw new Error("Your user profile has no employee_id.");
                if (!on) return;
                setEmployeeId(String(eid));
                const prof = await getEmployee(String(eid));
                if (!on) return;
                setEmployee(normalizeEmployee(prof));
            } catch (e) {
                if (on) setErr(e);
            } finally {
                if (on) setLoading(false);
            }
        })();
        return () => {
            on = false;
        };
    }, []);

    // default sub-route (/myinfo -> /myinfo/myinfo)
    useEffect(() => {
        if (location.pathname === "/myinfo") {
            navigate("/myinfo/myinfo", { replace: true });
        }
    }, [location.pathname, navigate]);

    const initials = useMemo(() => {
        const name = employee?.full_name || "E M";
        return name
            .split(" ")
            .filter(Boolean)
            .map((s) => s[0])
            .join("")
            .slice(0, 2)
            .toUpperCase();
    }, [employee]);

    return (
        <EmployeeContext.Provider
            value={{
                employeeId,
                employee,
                loading,
                error: err,
            }}
        >
            <div className="min-h-screen bg-slate-50">
                {/* Banner */}
                <SectionHeader
                    title={loading ? "My Profile" : employee?.full_name || "My Profile"}
                    subtitle={loading ? "" : employee?.role || ""}
                    right={(
                        <nav className="flex flex-wrap gap-2">
                            <Tab to="myinfo" label="My Info" />
                            <Tab to="benefits" label="Benefits" />
                            <Tab to="performance" label="Performance" />
                            <Tab to="training" label="Training" />
                            <Tab to="update" label="Update Info" />
                            <Tab to="leave" label="Leave Requests" />
                        </nav>
                    )}
                >
                </SectionHeader>

                {/* Content Area */}
                <div className="mx-auto max-w-7xl px-6 py-6 grid grid-cols-1 lg:grid-cols-12 gap-6">
                    {/* Sidebar */}
                    <aside className="lg:col-span-4">
                        <div className="rounded-2xl border bg-white shadow-sm">
                            <div className="p-4 space-y-4">
                                <div className="space-y-2">
                                    <Row icon={<Phone className="h-4 w-4" />} text={employee?.phone || "—"} />
                                    <Row icon={<Mail className="h-4 w-4" />} text={employee?.email || "—"} />
                                </div>
                                <hr className="my-2 border-slate-200" />
                                <div className="grid grid-cols-2 gap-4 text-sm">
                                    <div className="space-y-1">
                                        <div className="text-slate-500">Hire Date</div>
                                        <Row icon={<CalendarDays className="h-4 w-4 text-slate-600" />} text={employee?.hireDate || "—"} />
                                        <div className="text-slate-500 mt-3">Employment</div>
                                        <Row icon={<Briefcase className="h-4 w-4 text-slate-600" />} text={employee?.status || "—"} />
                                    </div>
                                    <div className="space-y-1">
                                        <div className="text-slate-500">Department</div>
                                        <Row icon={<Building2 className="h-4 w-4 text-slate-600" />} text={employee?.dept || "—"} />
                                        <div className="text-slate-500 mt-3">Location</div>
                                        <Row icon={<MapPin className="h-4 w-4 text-slate-600" />} text={employee?.locationTxt || "—"} />
                                    </div>
                                </div>
                                <hr className="my-2 border-slate-200" />
                                <div>
                                    <div className="text-slate-500 text-sm mb-1">Manager</div>
                                    <div className="flex items-center gap-2 text-slate-700">
                                        <Users className="h-4 w-4" /> <span>{employee?.manager || "—"}</span>
                                    </div>
                                </div>
                                {err && (
                                    <p className="text-sm text-red-600 break-words">
                                        Error: {String(err.message || err)}
                                    </p>
                                )}
                            </div>
                        </div>
                    </aside>

                    {/* Main */}
                    <main className="lg:col-span-8">
                        <div className="rounded-2xl border bg-white shadow-sm">
                            <div className="p-6">
                                {loading ? (
                                    <div className="space-y-3">
                                        <LoadingPulse className="h-5 w-40" />
                                        <LoadingPulse className="h-4 w-full" />
                                        <LoadingPulse className="h-4 w-4/5" />
                                        <LoadingPulse className="h-4 w-2/3" />
                                    </div>
                                ) : (
                                    <Outlet />
                                )}
                            </div>
                        </div>
                    </main>
                </div>
            </div>
        </EmployeeContext.Provider>
    );
}

function Row({ icon, text }) {
    return (
        <div className="flex items-center gap-2 text-slate-700">
            {icon}
            <span className="truncate">{typeof text === "object" ? JSON.stringify(text) : text}</span>
        </div>
    );
}

function Tab({ to, label }) {
    return (
        <NavLink
            to={to}
            className={({ isActive }) =>
                `px-3 py-2 rounded-xl text-sm font-medium transition-colors ${isActive ? "bg-primary/10 text-primary" : "text-onSurface/80 hover:text-primary"}`
            }
            end
        >
            {label}
        </NavLink>
    );
}
