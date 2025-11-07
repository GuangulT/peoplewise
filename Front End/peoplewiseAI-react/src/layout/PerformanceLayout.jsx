// src/layout/PerformanceLayout.jsx
import React from "react";
import { NavLink, Outlet, useLocation, matchPath } from "react-router-dom";
import {
    Box,
    Card,
    Tabs,
    Tab,
    Typography,
    Stack,
    Divider,
    Container,
} from "@mui/material";
import AssessmentIcon from "@mui/icons-material/Assessment";
import TrendingUpIcon from "@mui/icons-material/TrendingUp";
import LeaderboardIcon from "@mui/icons-material/Leaderboard";
import HubIcon from "@mui/icons-material/Hub";
import FlagIcon from "@mui/icons-material/Flag";
import PsychologyIcon from "@mui/icons-material/Psychology";
import EventAvailableIcon from "@mui/icons-material/EventAvailable";
import PaidIcon from "@mui/icons-material/Paid";
import ConstructionIcon from "@mui/icons-material/Construction";

const NAV = [
    { value: "/performance/summary", label: "Summary", icon: <AssessmentIcon fontSize="small" /> },
    { value: "/performance/manager", label: "Manager", icon: <LeaderboardIcon fontSize="small" /> },
    { value: "/performance/distribution", label: "Distribution", icon: <TrendingUpIcon fontSize="small" /> },
    { value: "/performance/alignment", label: "Alignment", icon: <HubIcon fontSize="small" /> },
    { value: "/performance/objectives", label: "Objectives", icon: <FlagIcon fontSize="small" /> },
    { value: "/performance/ai", label: "AI Insights", icon: <PsychologyIcon fontSize="small" /> },
    { value: "/performance/attendance", label: "Attendance", icon: <EventAvailableIcon fontSize="small" /> },
    { value: "/performance/compensation", label: "Compensation", icon: <PaidIcon fontSize="small" /> },
    { value: "/performance/skills", label: "Skills", icon: <ConstructionIcon fontSize="small" /> },
];

function Header() {
    const { pathname } = useLocation();

    // Robust match: consider the tab "active" if the path starts with the tab’s base path
    // (e.g., /performance/ai, /performance/ai/view/manager, etc.)
    const current =
        NAV.find(item =>
            matchPath({ path: item.value + "/*", end: false }, pathname)
            || matchPath({ path: item.value, end: true }, pathname)
        )?.value || "/performance/summary";

    return (
        <Card
            elevation={0}
            sx={{
                position: "sticky",
                top: 0,
                zIndex: theme => theme.zIndex.appBar - 1,
                borderRadius: 0,
                borderBottom: theme => `1px solid ${theme.palette.divider}`,
                bgcolor: "background.paper",
                backdropFilter: "saturate(180%) blur(6px)",
            }}
        >
            <Container maxWidth="xl">
                <Box sx={{ py: 2 }}>
                    <Stack direction="row" alignItems="center" spacing={2} flexWrap="wrap">
                        <AssessmentIcon color="primary" sx={{ fontSize: 24 }} />
                        <Box sx={{ mr: "auto" }}>
                            <Typography variant="h6" sx={{ lineHeight: 1.1 }}>
                                Performance Reviews
                            </Typography>
                            <Typography variant="body2" color="text.secondary">
                                Dashboards & analytics for reviews, ratings, objectives, and insights.
                            </Typography>
                        </Box>

                        {/* Tabs */}
                        <Box sx={{ width: "100%", mt: { xs: 1, md: 0 } }}>
                            <Tabs
                                value={current}
                                variant="scrollable"
                                scrollButtons="auto"
                                aria-label="Performance navigation"
                                sx={{
                                    ".MuiTab-root": { textTransform: "none", minHeight: 44 },
                                    ".MuiTabs-indicator": { height: 3 },
                                }}
                            >
                                {NAV.map(item => (
                                    <Tab
                                        key={item.value}
                                        value={item.value}
                                        disableRipple
                                        label={
                                            <Stack direction="row" spacing={1} alignItems="center">
                                                {item.icon}
                                                <span>{item.label}</span>
                                            </Stack>
                                        }
                                        component={NavLink}
                                        to={item.value}
                                    />
                                ))}
                            </Tabs>
                        </Box>
                    </Stack>
                </Box>
            </Container>
            <Divider />
        </Card>
    );
}

export default function PerformanceLayout() {
    return (
        <Box sx={{ bgcolor: "background.default", minHeight: "100%" }}>
            <Header />
            <Container maxWidth="xl" sx={{ py: 2 }}>
                <Outlet />
            </Container>
        </Box>
    );
}
