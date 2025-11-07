import React, { useState, useRef, useEffect } from 'react';
import { Search } from 'lucide-react';
import { useNavigate } from 'react-router-dom';
import { searchEmployees } from '../query/employees.js';

export default function SearchBar() {
    const [q, setQ] = useState('');
    const [suggestions, setSuggestions] = useState([]);
    const [open, setOpen] = useState(false);
    const [active, setActive] = useState(-1);
    const timer = useRef(null);
    const inputRef = useRef(null);
    const nav = useNavigate();

    useEffect(() => {
        return () => { if (timer.current) clearTimeout(timer.current); };
    }, []);

    useEffect(() => {
        if (!q || q.length < 2) {
            setSuggestions([]);
            setOpen(false);
            return;
        }
        // debounce
        if (timer.current) clearTimeout(timer.current);
        timer.current = setTimeout(async () => {
            try {
                const res = await searchEmployees({ q, page: 1, limit: 6 });
                const list = Array.isArray(res) ? res : (res.data || []);
                setSuggestions(list);
                setOpen(Boolean(list && list.length));
                setActive(-1);
            } catch (e) {
                setSuggestions([]);
                setOpen(false);
            }
        }, 250);
    }, [q]);

    function goToEmployee(emp) {
        if (!emp) return;
        const id = emp.employee_id || emp.id || emp.employeeId;
        if (id) nav(`/employees/${id}`);
        setQ('');
        setOpen(false);
    }

    function onKey(e) {
        if (!open) return;
        if (e.key === 'ArrowDown') {
            e.preventDefault();
            setActive(i => Math.min(i + 1, suggestions.length - 1));
        } else if (e.key === 'ArrowUp') {
            e.preventDefault();
            setActive(i => Math.max(i - 1, 0));
        } else if (e.key === 'Enter') {
            e.preventDefault();
            if (active >= 0 && suggestions[active]) goToEmployee(suggestions[active]);
        } else if (e.key === 'Escape') {
            setOpen(false);
        }
    }

    return (
        <div className="relative w-44 sm:w-64 md:w-72">
            <div className="flex items-center bg-white/90 backdrop-blur rounded-full shadow-sm border px-2 py-1">
                <Search className="h-4 w-4 text-slate-500 mr-2" />
                <input
                    ref={inputRef}
                    className="w-full outline-none text-sm bg-transparent placeholder:text-slate-400"
                    placeholder="Search people, roles or departments..."
                    value={q}
                    onChange={(e) => setQ(e.target.value)}
                    onKeyDown={onKey}
                    onFocus={() => { if (suggestions.length) setOpen(true); }}
                    aria-label="Search"
                />
                {q && (
                    <button className="text-xs text-slate-500 px-1" onClick={() => { setQ(''); setSuggestions([]); setOpen(false); inputRef.current?.focus(); }} aria-label="Clear">Clear</button>
                )}
            </div>

            {open && (
                <div className="absolute left-0 w-full mt-2 bg-white rounded-lg shadow-lg border z-50 overflow-hidden">
                    {suggestions.length === 0 && <div className="p-2 text-sm text-slate-600">No results</div>}
                    {suggestions.map((s, i) => {
                        const name = `${s.first_name || s.firstName || ''} ${s.last_name || s.lastName || ''}`.trim() || (s.employee || '—');
                        return (
                            <button
                                key={s.employee_id || s.id || i}
                                onClick={() => goToEmployee(s)}
                                className={`w-full text-left p-2 hover:bg-slate-50 flex items-center gap-2 ${i === active ? 'bg-slate-100' : ''}`}
                                onMouseEnter={() => setActive(i)}
                            >
                                <div className="flex-1">
                                    <div className="text-sm font-medium">{name}</div>
                                    <div className="text-xs text-slate-500">{s.job_title || s.role || ''} {s.dept_name ? `· ${s.dept_name}` : ''}</div>
                                </div>
                            </button>
                        );
                    })}
                </div>
            )}
        </div>
    );
}
