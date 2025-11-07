import { useId } from 'react';

/**
 * Generic text input
 *  - type: 'text' | 'email' | 'tel' | 'number' | 'password' ...
 */
export default function TextField({
    type = 'text',
    label,
    value,
    onChange,
    placeholder,
    required = false,
    disabled = false,
    error,
    helpText,
    prefix, // optional leading adornment (node)
    suffix, // optional trailing adornment (node)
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

            <div
                className={`flex items-center rounded-md border px-3 py-2 shadow-sm focus-within:ring-2
        ${error ? 'border-red-300 focus-within:ring-red-500' : 'border-gray-300 focus-within:ring-primary-500'}
        ${disabled ? 'bg-gray-50' : 'bg-white'}`}
            >
                {prefix ? <div className="mr-2 text-gray-500">{prefix}</div> : null}
                <input
                    id={id}
                    type={type}
                    value={value ?? ''}
                    onChange={(e) => onChange?.(e.target.value)}
                    placeholder={placeholder}
                    required={required}
                    disabled={disabled}
                    aria-describedby={[descId, errId].filter(Boolean).join(' ') || undefined}
                    className="w-full border-0 p-0 text-sm text-gray-900 placeholder:text-gray-400 focus:outline-none"
                />
                {suffix ? <div className="ml-2 text-gray-500">{suffix}</div> : null}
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

