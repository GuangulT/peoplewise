/**
 * Full-page skeleton with header + two cards
 */
export default function PageSkeleton() {
    return (
        <div className="animate-pulse space-y-6 p-6">
            <div className="h-7 w-64 rounded bg-gray-200" />
            <div className="grid gap-6 md:grid-cols-2">
                <div className="space-y-3 rounded-lg border border-gray-200 bg-white p-5">
                    <div className="h-5 w-40 rounded bg-gray-200" />
                    <div className="h-4 w-full rounded bg-gray-200" />
                    <div className="h-4 w-5/6 rounded bg-gray-200" />
                    <div className="h-4 w-3/5 rounded bg-gray-200" />
                </div>
                <div className="space-y-3 rounded-lg border border-gray-200 bg-white p-5">
                    <div className="h-5 w-40 rounded bg-gray-200" />
                    <div className="h-40 w-full rounded bg-gray-200" />
                </div>
            </div>
            <div className="rounded-lg border border-gray-200 bg-white p-5">
                <div className="mb-4 h-5 w-32 rounded bg-gray-200" />
                <div className="space-y-2">
                    {[...Array(6)].map((_, i) => (
                        <div key={i} className="h-4 w-full rounded bg-gray-200" />
                    ))}
                </div>
            </div>
        </div>
    );
}
