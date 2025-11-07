import { useId } from 'react';

/**
 * Props:
 *  - startDate, endDate: 'YYYY-MM-DD' (controlled) or omit for uncontrolled
 *  - onChange: ({startDate, endDate}) => void
 *  - min, max: 'YYYY-MM-DD'
 *  - required, disabled
 *  - label, helpText, error
 */
export default function DateRangePicker({
    startDate,
    endDate,
    onChange,
    min,
    max,
    required = false,
    disabled = false,
    label = 'Date range',
    helpText,
    error,
    className = '',
}) {
    const baseId = useId();
    const startId = `${baseId}-start`;
    const endId = `${baseId}-end`;
    const descId = helpText ? `${baseId}-desc` : undefined;
    const errId = error ? `${baseId}-err` : undefined;

    const handle = (which) => (e) => {
        const val = e.target.value || '';
        onChange?.({
            startDate: which === 'start' ? val : startDate ?? '',
            endDate: which === 'end' ? val : endDate ?? '',
        });
    };

    return (
        <div className={className}>
            <label className="mb-1 block text-sm font-medium text-gray-900">
                {label}{required ? ' *' : ''}
            </label>

            <div className="flex gap-3">
                <input
                    id={startId}
                    type="date"
                    value={startDate ?? ''}
                    onChange={handle('start')}
                    min={min}
                    max={max}
                    required={required}
                    disabled={disabled}
                    aria-describedby={[descId, errId].filter(Boolean).join(' ') || undefined}
                    className={`w-full rounded-md border px-3 py-2 text-sm shadow-sm focus:outline-none focus:ring-2
            ${error ? 'border-red-300 focus:ring-red-500' : 'border-gray-300 focus:ring-primary-500'}
            disabled:bg-gray-50`}
                />
                <span className="self-center text-gray-500">to</span>
                <input
                    id={endId}
                    type="date"
                    value={endDate ?? ''}
                    onChange={handle('end')}
                    min={min}
                    max={max}
                    required={required}
                    disabled={disabled}
                    aria-describedby={[descId, errId].filter(Boolean).join(' ') || undefined}
                    className={`w-full rounded-md border px-3 py-2 text-sm shadow-sm focus:outline-none focus:ring-2
            ${error ? 'border-red-300 focus:ring-red-500' : 'border-gray-300 focus:ring-primary-500'}
            disabled:bg-gray-50`}
                />
            </div>

            {helpText && !error && (
                <p id={descId} className="mt-1 text-xs text-gray-500">{helpText}</p>
            )}
            {error && (
                <p id={errId} role="alert" className="mt-1 text-xs text-red-600">{error}</p>
            )}
        </div>
    );
}
