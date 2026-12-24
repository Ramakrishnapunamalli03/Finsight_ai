export default function Sidebar({ conversations, activeId, onSelect, onNew, onDelete, onRename }) {
  return (
    <aside className="sidebar">
      <div className="brand">FinSight <span>AI</span></div>
      <button className="primary" onClick={onNew}>+ New chat</button>
      <div className="conv-list">
        {conversations.length === 0 && <p className="muted">No conversations yet</p>}
        {conversations.map((c) => (
          <div key={c.id} className={`conv ${c.id === activeId ? "active" : ""}`}>
            <button className="conv-title" onClick={() => onSelect(c.id)} title={c.title}>
              {c.title}
            </button>
            <button
              className="icon"
              title="Rename"
              onClick={() => {
                const t = window.prompt("Rename conversation", c.title);
                if (t && t.trim()) onRename(c.id, t.trim());
              }}
            >✎</button>
            <button
              className="icon"
              title="Delete"
              onClick={() => window.confirm("Delete this conversation?") && onDelete(c.id)}
            >✕</button>
          </div>
        ))}
      </div>
    </aside>
  );
}
