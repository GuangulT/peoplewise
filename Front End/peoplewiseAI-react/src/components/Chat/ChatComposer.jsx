// src/components/Chat/ChatComposer.jsx
import { useEffect, useRef, useState } from 'react';

export default function ChatComposer({
    onSend,
    disabled = false,
    placeholder = 'Type your message…',
    autoFocus = true,
}) {
    const [value, setValue] = useState('');
    const ref = useRef(null);

    useEffect(() => { if (autoFocus) ref.current?.focus(); }, [autoFocus]);

    const send = () => {
        const trimmed = value.trim();
        if (!trimmed || disabled) return;
        onSend?.(trimmed);
        setValue('');
    };

    const onKeyDown = (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            send();
        }
    };

    return (
        <div className="border-t bg-white p-3">
            <div className="flex items-end gap-2">
                <textarea
                    ref={ref}
                    value={value}
                    onChange={(e) => setValue(e.target.value)}
                    onKeyDown={onKeyDown}
                    placeholder={placeholder}
                    rows={1}
                    className="min-h-[44px] max-h-40 flex-1 resize-y rounded-lg border border-gray-300 px-3 py-2 text-sm focus:outline-none focus:ring-2 focus:ring-primary-500"
                    disabled={disabled}
                />
                <button
                    type="button"
                    onClick={send}
                    disabled={disabled || !value.trim()}
                    className="rounded-lg bg-primary-600 px-4 py-2 text-sm font-semibold text-white hover:bg-primary-700 disabled:opacity-50"
                >
                    Send
                </button>
            </div>
            <div className="mt-1 text-[11px] text-gray-500">Press Enter to send • Shift+Enter for newline</div>
        </div>
    );
}
