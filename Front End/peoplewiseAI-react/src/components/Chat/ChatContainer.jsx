// src/components/Chat/ChatContainer.jsx
import { useCallback, useEffect, useMemo, useRef, useState } from "react";
import ChatComposer from "./ChatComposer.jsx";
import MessageList from "./MessageList.jsx";
import { aiChat } from "../../query/ai.js";

export default function ChatContainer({
    title = "AI Assistant",
    systemPrompt,
    initialMessages = [],
    disabled = false,
    filters = null, // { from, to, department } optional — forwarded to /ai/chat
    className = "",
    onError,
}) {
    const [messages, setMessages] = useState(() =>
        initialMessages.length
            ? initialMessages
            : [
                ...(systemPrompt ? [{ id: "sys-1", role: "system", content: systemPrompt }] : []),
                { id: "hello-1", role: "assistant", content: "Hi! How can I help today?" },
            ]
    );
    const [busy, setBusy] = useState(false);
    const listRef = useRef(null);

    // autoscroll on new message
    useEffect(() => {
        listRef.current?.scrollTo?.({ top: listRef.current.scrollHeight, behavior: "smooth" });
    }, [messages]);

    const send = useCallback(
        async (text) => {
            if (!text || busy) return;

            const userMsg = { id: crypto.randomUUID(), role: "user", content: text };
            // optimistic append user + typing placeholder
            setMessages((m) => [...m, userMsg, { id: "typing", role: "assistant", content: "…" }]);
            setBusy(true);

            try {
                const payload = await aiChat({
                    message: text,
                    ...(filters?.from ? { from: filters.from } : {}),
                    ...(filters?.to ? { to: filters.to } : {}),
                    ...(filters?.department ? { department: filters.department } : {}),
                });

                const reply =
                    typeof payload === "string"
                        ? payload
                        : payload?.text ||
                        payload?.answer ||
                        payload?.summary ||
                        payload?.data ||
                        payload?.message ||
                        "(no response)";

                setMessages((m) => {
                    const withoutTyping = m.filter((x) => x.id !== "typing");
                    return [...withoutTyping, { id: crypto.randomUUID(), role: "assistant", content: String(reply) }];
                });
            } catch (e) {
                const msg = e?.message || "Something went wrong talking to AI.";
                onError?.(msg);
                setMessages((m) => {
                    const withoutTyping = m.filter((x) => x.id !== "typing");
                    return [
                        ...withoutTyping,
                        { id: crypto.randomUUID(), role: "assistant", content: `⚠️ ${msg}` },
                    ];
                });
            } finally {
                setBusy(false);
            }
        },
        [busy, filters, onError]
    );

    const header = useMemo(
        () => (
            <div className="border-b bg-white px-4 py-2">
                <h3 className="text-sm font-semibold">{title}</h3>
            </div>
        ),
        [title]
    );

    return (
        <div className={`flex h-full min-h-[360px] flex-col rounded-lg border bg-white ${className}`}>
            {header}
            <div ref={listRef} className="flex-1 overflow-auto p-3">
                <MessageList messages={messages} />
            </div>
            <ChatComposer onSend={send} disabled={disabled || busy} />
        </div>
    );
}
