import { useRef, useState } from "react";
import { api } from "../api.js";

const fmt = (b) => (b > 1048576 ? `${(b / 1048576).toFixed(1)} MB` : `${Math.max(1, Math.round(b / 1024))} KB`);

export default function Documents({ documents, selected, onToggle, onChange, onError, onDeleted }) {
  const inputRef = useRef(null);
  const [uploading, setUploading] = useState(false);
  const [drag, setDrag] = useState(false);

  async function upload(files) {
    if (!files.length) return;
    setUploading(true);
    try {
      await api.uploadDocuments([...files]);
      onChange();
    } catch (e) {
      onError(e.message);
    } finally {
      setUploading(false);
      if (inputRef.current) inputRef.current.value = "";
    }
  }

  const act = (fn) => fn().then(onChange).catch((e) => onError(e.message));

  return (
    <aside className="docs">
      <h2>Documents</h2>
      <div
        className={`drop ${drag ? "drag" : ""}`}
        onClick={() => inputRef.current?.click()}
        onDragOver={(e) => { e.preventDefault(); setDrag(true); }}
        onDragLeave={() => setDrag(false)}
        onDrop={(e) => { e.preventDefault(); setDrag(false); upload(e.dataTransfer.files); }}
      >
        {uploading ? "Uploading…" : "Drop files or click to upload"}
        <small>PDF, DOCX, TXT, MD, CSV</small>
        <input
          ref={inputRef}
          type="file"
          multiple
          hidden
          accept=".pdf,.txt,.md,.csv,.docx"
          onChange={(e) => upload(e.target.files)}
        />
      </div>

      <p className="muted small">Tick documents to limit answers to them; none ticked = search all.</p>

      <div className="doc-list">
        {documents.map((d) => (
          <div key={d.id} className="doc">
            <input
              type="checkbox"
              disabled={d.status !== "ready"}
              checked={selected.includes(d.id)}
              onChange={() => onToggle(d.id)}
            />
            <div className="doc-info">
              <div className="doc-name" title={d.filename}>{d.filename}</div>
              <div className="muted small">
                {fmt(d.size_bytes)} · <span className={`status ${d.status}`}>{d.status}</span>
                {d.status === "ready" && ` · ${d.num_chunks} chunks`}
              </div>
              {d.error && <div className="doc-error" title={d.error}>{d.error}</div>}
            </div>
            <button className="icon" title="Re-index" onClick={() => act(() => api.reindexDocument(d.id))}>⟳</button>
            <button
              className="icon"
              title="Delete"
              onClick={() => {
                if (!window.confirm(`Delete ${d.filename}?`)) return;
                onDeleted(d.id);
                act(() => api.deleteDocument(d.id));
              }}
            >✕</button>
          </div>
        ))}
        {documents.length === 0 && <p className="muted">No documents uploaded</p>}
      </div>
    </aside>
  );
}
