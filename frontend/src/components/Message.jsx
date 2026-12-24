import { useState } from "react";

export default function Message({ message }) {
  const [open, setOpen] = useState(false);
  const sources = message.sources ?? [];
  return (
    <div className={`bubble ${message.role}`}>
      <div className="content">{message.content}</div>
      {sources.length > 0 && (
        <div className="sources">
          <button className="link" onClick={() => setOpen(!open)}>
            {open ? "Hide" : "Show"} {sources.length} source{sources.length > 1 ? "s" : ""}
          </button>
          {open &&
            sources.map((s, i) => (
              <div className="source" key={i}>
                <div className="source-head">
                  [{i + 1}] {s.filename}
                  {s.page != null && ` · p.${s.page}`}
                  {s.score != null && ` · ${s.score.toFixed(3)}`}
                </div>
                <div className="source-text">{s.text}</div>
              </div>
            ))}
        </div>
      )}
    </div>
  );
}
