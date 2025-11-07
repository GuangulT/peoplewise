import { useId } from 'react';

/**
 * Headless select
 *  - options: [{ value, label, disabled? }]
 *  - value, onChange
 */
export default function Select({
    label,
    options = [],
    value,
    onChange,
    placeholder = 'Select…',
    required = false,
    disabled = false,
    error,
    helpText,
    className = '',
}) {
    const id = useId();
    const descId = helpText ? `${id}-desc` : undefined;
    const errId = error ? `${id}-err` : undefined;

    return (
        <div className={className}>
            {label && (
                <label htmlFor={id} className="mb-1 block text-sm font-medium text-gray-900">
                    {label}{required ? ' *' : ''}
                </label>
            )}
            <select
                id={id}
                value={value ?? ''}
                onChange={(e) => onChange?.(e.target.value)}
                required={required}
                disabled={disabled}
                aria-describedby={[descId, errId].filter(Boolean).join(' ') || undefined}
                className={`w-full rounded-md border bg-white px-3 py-2 text-sm shadow-sm focus:outline-none focus:ring-2
          ${error ? 'border-red-300 focus:ring-red-500' : 'border-gray-300 focus:ring-primary-500'}
          disabled:bg-gray-50`}
            >
                <option value="" disabled>{placeholder}</option>
                {options.map((opt) => (
                    <option key={opt.value} value={opt.value} disabled={opt.disabled}>
                        {opt.label}
                    </option>
                ))}
            </select>

            {helpText && !error && (
                <p id={descId} className="mt-1 text-xs text-gray-500">{helpText}</p>
            )}
            {error && (
                <p id={errId} role="alert" className="mt-1 text-xs text-red-600">{error}</p>
            )}
        </div>
    );
}
