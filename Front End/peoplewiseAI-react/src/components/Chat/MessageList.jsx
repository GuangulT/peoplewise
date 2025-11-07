// src/components/Chat/MessageList.jsx
import MessageBubble from "./MessageBubble.jsx";

export default function MessageList({ messages, showSystem = false }) {
    if (!Array.isArray(messages) || messages.length === 0) {
        return <div className="text-center text-xs text-gray-500">No messages yet.</div>;
    }
    return (
        <ul className="space-y-2">
            {messages
                .filter((m) => (showSystem ? true : m.role !== "system"))
                .map((m) => (
                    <li key={m.id}>
                        <MessageBubble role={m.role} content={m.content} />
                    </li>
                ))}
        </ul>
    );
}
