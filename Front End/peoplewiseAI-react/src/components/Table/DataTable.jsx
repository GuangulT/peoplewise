import { useMemo, useState } from 'react';
import Spinner from '../Loading/Spinner';

/**
 * Super-light data table
 *  - columns: [{ key, header, render?(row), className? }]
 *  - data: array
 *  - loading, emptyMessage
 *  - sortable?: boolean (string/number sort)
 *  - initialSort?: { key, dir: 'asc'|'desc' }
 *  - pageSize?: number
 */
export default function DataTable({
    columns,
    data = [],
    loading = false,
    emptyMessage = 'No records found.',
    sortable = true,
    initialSort,
    pageSize = 10,
}) {
    const [sort, setSort] = useState(initialSort ?? null);
    const [page, setPage] = useState(1);

    const sorted = useMemo(() => {
        if (!sortable || !sort) return data;
        const { key, dir } = sort;
        const copy = [...data];
        copy.sort((a, b) => {
            const va = a?.[key];
            const vb = b?.[key];
            if (va == null && vb == null) return 0;
            if (va == null) return dir === 'asc' ? -1 : 1;
            if (vb == null) return dir === 'asc' ? 1 : -1;
            if (typeof va === 'number' && typeof vb === 'number') {
                return dir === 'asc' ? va - vb : vb - va;
            }
            return dir === 'asc'
                ? String(va).localeCompare(String(vb))
                : String(vb).localeCompare(String(va));
        });
        return copy;
    }, [data, sortable, sort]);

    const totalPages = Math.max(1, Math.ceil(sorted.length / pageSize));
    const pageData = useMemo(() => {
        const start = (page - 1) * pageSize;
        return sorted.slice(start, start + pageSize);
    }, [sorted, page, pageSize]);

    const toggleSort = (key) => {
        if (!sortable) return;
        setPage(1);
        setSort((s) => {
            if (!s || s.key !== key) return { key, dir: 'asc' };
            if (s.dir === 'asc') return { key, dir: 'desc' };
            return null; // unsort on third click
        });
    };

    return (
        <div className="overflow-hidden rounded-lg border border-gray-200 bg-white">
            <div className="relative overflow-x-auto">
                <table className="min-w-full divide-y divide-gray-200 text-sm">
                    <thead className="bg-gray-50">
                        <tr>
                            {columns.map((c, ci) => {
                                const active = sort?.key === c.key;
                                return (
                                    <th
                                        key={c.key ?? ci}
                                        scope="col"
                                        className={`px-4 py-3 text-left font-semibold text-gray-700 ${c.className || ''}`}
                                    >
                                        <button
                                            type="button"
                                            onClick={() => toggleSort(c.key)}
                                            className={`inline-flex items-center gap-1 ${sortable ? 'hover:text-gray-900' : ''}`}
                                        >
                                            {c.header}
                                            {active && (
                                                <span className="text-xs text-gray-500">
                                                    {sort?.dir === 'asc' ? '▲' : '▼'}
                                                </span>
                                            )}
                                        </button>
                                    </th>
                                );
                            })}
                        </tr>
                    </thead>

                    <tbody className="divide-y divide-gray-100">
                        {loading ? (
                            <tr>
                                <td colSpan={columns.length} className="px-4 py-8 text-center">
                                    <div className="inline-flex items-center gap-2 text-gray-500">
                                        <Spinner /> <span>Loading…</span>
                                    </div>
                                </td>
                            </tr>
                        ) : pageData.length === 0 ? (
                            <tr>
                                <td colSpan={columns.length} className="px-4 py-10 text-center text-gray-500">
                                    {emptyMessage}
                                </td>
                            </tr>
                        ) : (
                            pageData.map((row, i) => (
                                <tr key={row.id ?? `r-${i}`} className="hover:bg-gray-50">
                                    {columns.map((c, ci) => (
                                        <td key={`${row.id ?? `r-${i}`}-${c.key ?? ci}`} className={`whitespace-nowrap px-4 py-3 text-gray-900 ${c.className || ''}`}>
                                            {c.render ? c.render(row) : String(row[c.key] ?? '')}
                                        </td>
                                    ))}
                                </tr>
                            ))
                        )}
                    </tbody>
                </table>
            </div>

            {/* Pagination */}
            {!loading && totalPages > 1 && (
                <div className="flex items-center justify-between border-t px-4 py-3 text-sm">
                    <div className="text-gray-600">
                        Page <span className="font-medium">{page}</span> of <span className="font-medium">{totalPages}</span>
                    </div>
                    <div className="flex items-center gap-2">
                        <button
                            type="button"
                            onClick={() => setPage((p) => Math.max(1, p - 1))}
                            disabled={page === 1}
                            className="rounded-md border border-gray-300 bg-white px-3 py-1.5 text-gray-700 hover:bg-gray-50 disabled:cursor-not-allowed disabled:opacity-50"
                        >
                            Previous
                        </button>
                        <button
                            type="button"
                            onClick={() => setPage((p) => Math.min(totalPages, p + 1))}
                            disabled={page === totalPages}
                            className="rounded-md border border-gray-300 bg-white px-3 py-1.5 text-gray-700 hover:bg-gray-50 disabled:cursor-not-allowed disabled:opacity-50"
                        >
                            Next
                        </button>
                    </div>
                </div>
            )}
        </div>
    );
}
