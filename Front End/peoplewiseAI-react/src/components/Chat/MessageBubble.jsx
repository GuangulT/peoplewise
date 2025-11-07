// src/components/Chat/MessageBubble.jsx
import MarkdownRenderer from "./MarkdownRenderer.jsx";

const roleStyle = {
    user: "bg-primary-600 text-white",
    assistant: "bg-gray-100 text-gray-900",
    system: "bg-amber-50 text-amber-900 border border-amber-200",
};

const wrapperJustify = {
    user: "justify-end",
    assistant: "justify-start",
    system: "justify-center",
};

export default function MessageBubble({ role = "assistant", content = "" }) {
    const cls =
        "inline-block max-w-[85%] whitespace-pre-wrap rounded-2xl px-3 py-2 text-sm md:max-w-[70%] " +
        (roleStyle[role] || roleStyle.assistant);

    return (
        <div className={`flex ${wrapperJustify[role] || wrapperJustify.assistant}`}>
            <div className={cls}>
                <MarkdownRenderer text={String(content ?? "")} />
            </div>
        </div>
    );
}
