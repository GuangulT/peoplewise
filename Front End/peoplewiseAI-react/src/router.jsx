// src/router.jsx
import React from "react";
import { createBrowserRouter, Navigate, Outlet } from "react-router-dom";

// App shell
import AppShell from "./layout/AppShell.jsx";

// Auth pages
import Login from "./pages/Login/Login.jsx";
import Logout from "./pages/Logout/Logout.jsx";

// Role helper
import useHasRole from "./auth/useHasRole.js";

// Dashboards
import EmployeeDashboard from "./pages/Dashboard/employeeDashboard.jsx";
import ManagerDashboard from "./pages/Dashboard/managerDashboard.jsx";

// Personnel
import Directory from "./pages/Personnel/Directory.jsx";
import EmployeeProfile from "./pages/Personnel/employeeProfile.jsx"; // note: file is lowercase
import OrgChart from "./pages/Personnel/orgChart.jsx";
import Department from "./pages/Personnel/Department.jsx";

// Hiring (expanded)
import JobsList from "./pages/Hiring/JobsList.jsx";
import JobCreate from "./pages/Hiring/JobCreate.jsx";
import JobEdit from "./pages/Hiring/JobEdit.jsx";
import Candidates from "./pages/Hiring/candidates.jsx";
import CandidateRanking from "./pages/Hiring/CandidateRanking.jsx";
import ResumeScreen from "./pages/Hiring/ResumeScreen.jsx";

// Support pages
import HrCases from "./pages/Support/HrCases.jsx";
import Certifications from "./pages/Support/certifications.jsx";
import WorkAuthorizations from "./pages/Support/workAuthorizations.jsx";

// My Info pages
import MyInfo from "./pages/Myinfo/myinfo.jsx";
import MyInfoUpdate from "./pages/Myinfo/UpdateInfo.jsx";
import MyInfoTraining from "./pages/Myinfo/Training.jsx";
import MyInfoLeave from "./pages/Myinfo/leave.jsx"; // note: file is lowercase
import MyInfoPerformance from "./pages/Myinfo/Performance.jsx";
import MyInfoBenefits from "./pages/Myinfo/Benefits.jsx";

// Layouts
import MyInfoLayout from "./layout/myinfoLayout.jsx";
import PerformanceLayout from "./layout/PerformanceLayout.jsx";
import PersonnelLayout from "./layout/PersonnelLayout.jsx";
import HRManagementLayout from "./layout/HRManagementLayout.jsx";
import HiringLayout from "./layout/HiringLayout.jsx";
import SupportLayout from "./layout/SupportLayout.jsx";

// HR Management: Assets
import AssetsInventory from "./pages/HRManagement/Assets/Inventory.jsx";
import AssetsCreate from "./pages/HRManagement/Assets/Create.jsx";
import AssetsAssignments from "./pages/HRManagement/Assets/Assignments.jsx";
import AssetsReturns from "./pages/HRManagement/Assets/Returns.jsx";

// HR Management: HR Cases
import HRCasesList from "./pages/HRManagement/HRCases/List.jsx";
import HRCasesCreate from "./pages/HRManagement/HRCases/Create.jsx";
import HRCasesDetail from "./pages/HRManagement/HRCases/Detail.jsx";

// HR Management: Leave
import LeaveRequests from "./pages/HRManagement/Leave/requests.jsx";
import LeaveApprovals from "./pages/HRManagement/Leave/approvals.jsx";
import LeaveBalances from "./pages/HRManagement/Leave/balances.jsx";
import LeaveCalendar from "./pages/HRManagement/Leave/calendar.jsx";
import LeaveHolidays from "./pages/HRManagement/Leave/holidays.jsx";
import LeavePolicies from "./pages/HRManagement/Leave/policies.jsx";
import LeaveAdjustments from "./pages/HRManagement/Leave/Adjustments.jsx";

// Performance suite
import Summary from "./pages/Performance/Summary.jsx";
import Manager from "./pages/Performance/Manager.jsx";
import Distribution from "./pages/Performance/Distribution.jsx";
import Alignment from "./pages/Performance/Alignment.jsx";
import Objectives from "./pages/Performance/Objectives.jsx";
import AIInsights from "./pages/Performance/AIInsights.jsx";
import AttendanceCorrelation from "./pages/Performance/AttendanceCorrelation.jsx";
import Compensation from "./pages/Performance/Compensation.jsx";
import PerfSkills from "./pages/Performance/Skills.jsx";

// --- Lightweight section layouts (no files needed) ---


// === Dashboard chooser ===
function DashboardRouter() {
    const isManager = useHasRole(["manager", "hr", "admin"]);
    return isManager ? <ManagerDashboard /> : <EmployeeDashboard />;
}

// === Main router config ===
export const router = createBrowserRouter([
    { path: "/login", element: <Login /> },
    { path: "/logout", element: <Logout /> },

    {
        element: <AppShell />, // Global shell with Header + Footer
        children: [
            // Dashboard
            { path: "/", element: <DashboardRouter /> },

            // Support (inline layout to avoid missing file import)
            {
                path: "/support",
                element: <SupportLayout />,
                children: [
                    { index: true, element: <Certifications /> },
                    { path: "certifications", element: <Certifications /> },
                    { path: "hr-cases", element: <HrCases /> },
                    { path: "work-authorizations", element: <WorkAuthorizations /> },
                ],
            },

            // My Info (with its own layout)
            {
                path: "/myinfo",
                element: <MyInfoLayout />,
                children: [
                    { index: true, element: <MyInfo /> },
                    { path: "myinfo", element: <MyInfo /> }, // optional dup for /myinfo/myinfo
                    { path: "benefits", element: <MyInfoBenefits /> },
                    { path: "performance", element: <MyInfoPerformance /> },
                    { path: "training", element: <MyInfoTraining /> },
                    { path: "update", element: <MyInfoUpdate /> },
                    { path: "leave", element: <MyInfoLeave /> },
                ],
            },

            // Personnel
            {
                path: "/personnel",
                element: <PersonnelLayout />,
                handle: { roles: ["hr", "admin"] },
                children: [
                    { index: true, element: <Directory /> },
                    { path: "directory", element: <Directory /> },
                    { path: "profile/:employeeId", element: <EmployeeProfile /> },
                    { path: "departments", element: <Department /> },
                    { path: "org-chart", element: <OrgChart /> },
                ],
            },

            // Hiring (inline layout)
            {
                path: "/hiring",
                element: <HiringLayout />,
                children: [
                    { path: "jobs", element: <JobsList /> },
                    { path: "jobs/create", element: <JobCreate /> },
                    { path: "jobs/:id/edit", element: <JobEdit /> },
                    { path: "candidates", element: <Candidates /> },
                    { path: "ranking", element: <CandidateRanking /> },
                    { path: "resume-screen", element: <ResumeScreen /> },
                ],
            },


            {
                path: "/hr",
                element: <HRManagementLayout />,
                children: [
                    // redirect /hr -> /hr/assets
                    { index: true, element: <Navigate to="assets" replace /> },

                    // Assets
                    {
                        path: "assets",
                        children: [
                            { index: true, element: <AssetsInventory /> },
                            { path: "inventory", element: <AssetsInventory /> },
                            { path: "create", element: <AssetsCreate /> },
                            { path: "assignments", element: <AssetsAssignments /> },
                            { path: "returns", element: <AssetsReturns /> },
                        ],
                    },

                    // HR Cases
                    {
                        path: "hr-cases",
                        children: [
                            { index: true, element: <HRCasesList /> },
                            { path: "list", element: <HRCasesList /> },
                            { path: "create", element: <HRCasesCreate /> },
                            { path: ":id", element: <HRCasesDetail /> },
                        ],
                    },

                    // Leave
                    {
                        path: "leave",
                        children: [
                            { index: true, element: <LeaveRequests /> },
                            { path: "requests", element: <LeaveRequests /> },
                            { path: "approvals", element: <LeaveApprovals /> },
                            { path: "balances", element: <LeaveBalances /> },
                            { path: "calendar", element: <LeaveCalendar /> },
                            { path: "holidays", element: <LeaveHolidays /> },
                            { path: "policies", element: <LeavePolicies /> },
                            { path: "adjustments", element: <LeaveAdjustments /> },
                        ],
                    },
                ],
            },

            // Performance (has its own layout)
            {
                path: "/performance",
                element: <PerformanceLayout />,
                handle: { roles: ["hr", "admin"] },
                children: [
                    { index: true, element: <Navigate to="summary" replace /> },
                    { path: "summary", element: <Summary /> },
                    { path: "manager", element: <Manager /> },
                    { path: "distribution", element: <Distribution /> },
                    { path: "alignment", element: <Alignment /> },
                    { path: "objectives", element: <Objectives /> },
                    { path: "ai", element: <AIInsights /> },
                    { path: "attendance", element: <AttendanceCorrelation /> },
                    { path: "compensation", element: <Compensation /> },
                    { path: "skills", element: <PerfSkills /> },
                    { path: "*", element: <Navigate to="summary" replace /> },
                ],
            },
        ],
    },
]);

export default router;
