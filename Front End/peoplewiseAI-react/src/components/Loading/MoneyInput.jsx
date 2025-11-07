import { useEffect, useMemo, useRef, useState } from 'react';

/**
 * Currency-safe input:
 *  - value: number | string (decimal, e.g., "1234.56")
 *  - onChange: (decimalString) => void
 *  - currency: 'USD' (formatting only; value remains decimal string)
 *  - locale: e.g. 'en-US'
 */
export default function MoneyInput({
    value,
    onChange,
    currency = 'USD',
    locale = 'en-US',
    label = 'Amount',
    placeholder = '0.00',
    required = false,
    disabled = false,
    error,
    helpText,
    className = '',
}) {
    const [raw, setRaw] = useState(value ?? '');
    const didInit = useRef(false);

    useEffect(() => {
        // keep internal in sync if parent changes
        if (didInit.current) setRaw(value ?? '');
    }, [value]);

    useEffect(() => { didInit.current = true; }, []);

    const fmt = useMemo(
        () => new Intl.NumberFormat(locale, { style: 'currency', currency, minimumFractionDigits: 2 }),
        [locale, currency]
    );

    const pretty = useMemo(() => {
        const num = Number(raw);
        return Number.isFinite(num) ? fmt.format(num) : '';
    }, [raw, fmt]);

    const handleChange = (e) => {
        // accept only digits & single dot
        const next = e.target.value.replace(/[^\d.]/g, '');
        const parts = next.split('.');
        const normalized = parts.length > 2 ? `${parts[0]}.${parts.slice(1).join('')}` : next;
        setRaw(normalized);
        onChange?.(normalized);
    };

    return (
        <div className={className}>
            <label className="mb-1 block text-sm font-medium text-gray-900">
                {label}{required ? ' *' : ''}
            </label>

            <div
                className={`flex items-center rounded-md border px-3 py-2 shadow-sm focus-within:ring-2
        ${error ? 'border-red-300 focus-within:ring-red-500' : 'border-gray-300 focus-within:ring-primary-500'}
        ${disabled ? 'bg-gray-50' : 'bg-white'}`}
            >
                <span className="mr-2 select-none text-gray-500">{fmt.formatToParts(0)[0]?.value || '$'}</span>
                <input
                    type="text"
                    inputMode="decimal"
                    placeholder={placeholder}
                    value={raw}
                    onChange={handleChange}
                    required={required}
                    disabled={disabled}
                    className="w-full border-0 p-0 text-sm text-gray-900 placeholder:text-gray-400 focus:outline-none"
                />
                <span className="ml-2 select-none text-xs text-gray-500">{pretty}</span>
            </div>

            {helpText && !error && (
                <p className="mt-1 text-xs text-gray-500">{helpText}</p>
            )}
            {error && (
                <p role="alert" className="mt-1 text-xs text-red-600">{error}</p>
            )}
        </div>
    );
}
