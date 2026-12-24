import { useEffect, useRef, useState } from "react";
import Message from "./Message.jsx";

const SUGGESTIONS = [
  "Summarize the key takeaways of this report",
  "What were the main revenue drivers?",
  "What risks does management highlight?",
];

export default function Chat({ messages, sending, error, onDismissError, onSend, scopeCount, readyCount }) {
  const [text, setText] = useState("");
  const endRef = useRef(null);

  useEffect(() => {
    endRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, sending]);

  function submit(q = text) {
    const question = q.trim();
    if (!question || sending) return;
    setText("");
    onSend(question);
  }

  return (
    <main className="chat">
      <div className="messages">
        {messages.length === 0 ? (
          <div className="empty">
            <h1>Ask about your financial documents</h1>
            <p className="muted">
              {readyCount === 0
                ? "Upload a report on the right to get started."
                : scopeCount
                ? `Searching ${scopeCount} selected document(s).`
                : `Searching all ${readyCount} ready document(s).`}
            </p>
            <div className="suggestions">
              {SUGGESTIONS.map((s) => (
                <button key={s} onClick={() => submit(s)}>{s}</button>
              ))}
            </div>
          </div>
        ) : (
          messages.map((m) => <Message key={m.id} message={m} />)
        )}
        {sending && <div className="bubble assistant typing">Thinking…</div>}
        <div ref={endRef} />
      </div>

      {error && (
        <div className="error" onClick={onDismissError}>{error} <span>(click to dismiss)</span></div>
      )}

      <form className="composer" onSubmit={(e) => { e.preventDefault(); submit(); }}>
        <textarea
          value={text}
          rows={1}
          placeholder="Ask a question…"
          onChange={(e) => setText(e.target.value)}
          onKeyDown={(e) => {
            if (e.key === "Enter" && !e.shiftKey) { e.preventDefault(); submit(); }
          }}
        />
        <button className="primary" disabled={sending || !text.trim()}>Send</button>
      </form>
    </main>
  );
}
