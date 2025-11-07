// C:\Users\tewod\Documents\Endless-Moments-HR\Front End\peoplewiseAI-react\src\layout\PageHeader.jsx
import { NavLink } from 'react-router-dom';
import useHasRole from '../auth/useHasRole.js';
import { Bell } from 'lucide-react';
import { useEffect, useState, useRef } from 'react';
import { listEvents, testNotification } from '../query/notifications.js';
import SearchBar from '../components/SearchBar.jsx';
function Header() {
    const isAdmin = useHasRole('admin');
    const isHR = useHasRole('hr', 'admin');
    const isUser = useHasRole('user', 'hr', 'admin');

    // Keep Log out handled separately so it sits at the far right of the header
    const nav = [
        { to: "/", label: "Dashboard", show: isUser },
        { to: "/myinfo", label: "My Info", show: isUser },
        { to: "/personnel", label: "Personnel", show: isHR },
        { to: "/performance", label: "Performance Reviews", show: isHR },
        { to: "/hr", label: "HR Management", show: isHR },
        { to: "/hiring", label: "Hiring", show: isUser },
        { to: "/support", label: "Support", show: isUser },
    ];


    const navClasses = ({ isActive }) => ['px-3 py-2 rounded-md text-sm font-medium transition-colors',
        isActive ? "text-primary border-b-2 border-primary" : "text-onSurface/80 hover:text-primary"].join(' ');



    return (
        <header className="sticky top-0 z-40 flex items-center justify-between gap-4 bg-surface/95 px-6 py-3 backdrop-blur-md border-b border-slate-200 shadow-md">
            <div className="flex items-center gap-4 mr-4">
                <h1 className="text-xl font-bold tracking-tight text-primary sm:text-2xl">PeoplewiseAI</h1>
            </div>

            {/* Center area: nav + search. nav will not wrap; it scrolls horizontally if needed */}
            <div className="flex-1 flex items-center gap-4 min-w-0">
                <nav className="flex items-center gap-2 sm:gap-4 overflow-x-auto whitespace-nowrap min-w-0">
                    {nav.filter(n => n.show).map(n => (
                        <NavLink key={n.to} to={n.to} className={navClasses}>
                            {n.label}
                        </NavLink>
                    ))}
                </nav>

                <div className="flex-shrink-0">
                    <SearchBar />
                </div>
            </div>

            {/* Right area: notifications + logout */}
            <div className="ml-4 flex items-center gap-3">
                <NotificationsBell />
                {isUser && (
                    <NavLink to="/logout" className="text-sm text-onSurface/80 hover:text-primary px-3 py-2 rounded-md">Log out</NavLink>
                )}
            </div>
        </header>
    );
}
export default Header

function NotificationsBell() {
    const [open, setOpen] = useState(false);
    const [events, setEvents] = useState([]);
    const [loading, setLoading] = useState(false);
    const [err, setErr] = useState(null);
    const ref = useRef();

    useEffect(() => {
        function onClick(e) {
            if (ref.current && !ref.current.contains(e.target)) setOpen(false);
        }
        window.addEventListener('click', onClick);
        return () => window.removeEventListener('click', onClick);
    }, []);

    useEffect(() => {
        let on = true;
        if (!open) return;
        (async () => {
            setLoading(true);
            try {
                const res = await listEvents({ page: 1, limit: 10 });
                if (!on) return;
                setEvents(Array.isArray(res) ? res : (res.data || []));
            } catch (e) {
                if (on) setErr(e);
            } finally {
                if (on) setLoading(false);
            }
        })();
        return () => {
            on = false;
        };
    }, [open]);

    async function handleTest() {
        try {
            await testNotification();
            // refresh
            const res = await listEvents({ page: 1, limit: 10 });
            setEvents(Array.isArray(res) ? res : (res.data || []));
        } catch (e) {
            setErr(e);
        }
    }

    const unread = events.length;

    return (
        <div className="relative" ref={ref}>
            <button
                className="relative p-2 rounded hover:bg-slate-100"
                onClick={(e) => { e.stopPropagation(); setOpen(!open); }}
                aria-label="Notifications"
            >
                <Bell className="h-5 w-5 text-slate-700" />
                {unread > 0 && (
                    <span className="absolute -top-0.5 -right-0.5 inline-flex items-center justify-center h-4 w-4 rounded-full bg-red-600 text-white text-xs">{unread}</span>
                )}
            </button>

            {open && (
                <div className="absolute right-0 mt-2 w-96 rounded shadow-lg bg-white border z-50">
                    <div className="p-2 border-b flex items-center justify-between">
                        <div className="font-medium">Notifications</div>
                        <button className="text-xs text-slate-600" onClick={handleTest}>Send test</button>
                    </div>
                    <div className="max-h-64 overflow-auto p-2">
                        {loading && <div className="text-sm text-slate-600">Loading…</div>}
                        {err && <div className="text-sm text-red-600">Error: {String(err.message || err)}</div>}
                        {!loading && events.length === 0 && <div className="text-sm text-slate-600">No recent notifications.</div>}
                        {!loading && events.map((ev) => (
                            <div key={ev.event_id || ev.id} className="p-2 border-b last:border-b-0">
                                <div className="text-sm font-medium">{ev.event_type}</div>
                                <div className="text-xs text-slate-600">{(ev.payload_json && ev.payload_json.message) || JSON.stringify(ev.payload_json) || '—'}</div>
                                <div className="text-xs text-slate-400">{new Date(ev.created_at).toLocaleString()}</div>
                            </div>
                        ))}
                    </div>
                </div>
            )}
        </div>
    );
}
