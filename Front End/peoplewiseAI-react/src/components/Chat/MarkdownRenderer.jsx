// src/components/Chat/MarkdownRenderer.jsx
export default function MarkdownRenderer({ text = "" }) {
    // very small markdown → HTML converter (safe-ish), no external libs
    const esc = (s) =>
        s
            .replaceAll("&", "&amp;")
            .replaceAll("<", "&lt;")
            .replaceAll(">", "&gt;");

    let html = esc(text);

    // code ticks `code`
    html = html.replace(/`([^`]+)`/g, "<code class='rounded bg-black/10 px-1 py-0.5'>$1</code>");
    // **bold** and *italic*
    html = html.replace(/\*\*([^*]+)\*\*/g, "<strong>$1</strong>");
    html = html.replace(/\*([^*]+)\*/g, "<em>$1</em>");
    // [label](url)
    html = html.replace(
        /\[([^\]]+)\]\((https?:\/\/[^\s)]+)\)/g,
        "<a class='underline decoration-dotted hover:decoration-solid' href='$2' target='_blank' rel='noreferrer'>$1</a>"
    );
    // line breaks
    html = html.replace(/\n/g, "<br/>");

    return <span dangerouslySetInnerHTML={{ __html: html }} />;
}
