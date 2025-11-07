// src/layout/AppShell.jsx
import React from "react";
import { Outlet } from "react-router-dom";
import PageHeader from "./PageHeader.jsx";
import Footer from "./Footer.jsx";

export default function AppShell() {
    return (
        <div className="min-h-screen flex flex-col">
            <PageHeader />
            <main className="flex-1 px-4 py-4">
                <Outlet />
            </main>
            <Footer />
        </div>
    );
}
