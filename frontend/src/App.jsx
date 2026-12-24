import { useCallback, useEffect, useRef, useState } from "react";
import { api } from "./api.js";
import Sidebar from "./components/Sidebar.jsx";
import Chat from "./components/Chat.jsx";
import Documents from "./components/Documents.jsx";

export default function App() {
  const [conversations, setConversations] = useState([]);
  const [activeId, setActiveId] = useState(null);
  const [messages, setMessages] = useState([]);
  const [documents, setDocuments] = useState([]);
  const [selectedDocs, setSelectedDocs] = useState([]);
  const [sending, setSending] = useState(false);
  const [error, setError] = useState("");

  const refreshConversations = useCallback(
    () => api.listConversations().then(setConversations).catch((e) => setError(e.message)),
    []
  );
  const refreshDocuments = useCallback(
    () => api.listDocuments().then(setDocuments).catch((e) => setError(e.message)),
    []
  );

  useEffect(() => {
    refreshConversations();
    refreshDocuments();
  }, [refreshConversations, refreshDocuments]);

  // Poll while any document is still being processed.
  const busy = documents.some((d) => d.status === "uploaded" || d.status === "processing");
  useEffect(() => {
    if (!busy) return;
    const t = setInterval(refreshDocuments, 2000);
    return () => clearInterval(t);
  }, [busy, refreshDocuments]);

  async function openConversation(id) {
    setError("");
    setActiveId(id);
    try {
      setMessages((await api.getConversation(id)).messages);
    } catch (e) {
      setError(e.message);
    }
  }

  function newChat() {
    setActiveId(null);
    setMessages([]);
    setError("");
  }

  async function deleteConversation(id) {
    await api.deleteConversation(id).catch((e) => setError(e.message));
    if (id === activeId) newChat();
    refreshConversations();
  }

  async function renameConversation(id, title) {
    await api.renameConversation(id, title).catch((e) => setError(e.message));
    refreshConversations();
  }

  async function send(question) {
    setError("");
    setSending(true);
    const optimistic = { id: `tmp-${Date.now()}`, role: "user", content: question };
    setMessages((m) => [...m, optimistic]);
    try {
      const res = await api.chat(question, activeId, selectedDocs);
      setActiveId(res.conversation_id);
      setMessages((m) => [...m.filter((x) => x !== optimistic), res.user_message, res.assistant_message]);
      refreshConversations();
    } catch (e) {
      setMessages((m) => m.filter((x) => x !== optimistic));
      setError(e.message);
    } finally {
      setSending(false);
    }
  }

  const readyDocs = documents.filter((d) => d.status === "ready");

  return (
    <div className="app">
      <Sidebar
        conversations={conversations}
        activeId={activeId}
        onSelect={openConversation}
        onNew={newChat}
        onDelete={deleteConversation}
        onRename={renameConversation}
      />
      <Chat
        messages={messages}
        sending={sending}
        error={error}
        onDismissError={() => setError("")}
        onSend={send}
        scopeCount={selectedDocs.length}
        readyCount={readyDocs.length}
      />
      <Documents
        documents={documents}
        selected={selectedDocs}
        onToggle={(id) =>
          setSelectedDocs((s) => (s.includes(id) ? s.filter((x) => x !== id) : [...s, id]))
        }
        onChange={refreshDocuments}
        onError={setError}
        onDeleted={(id) => setSelectedDocs((s) => s.filter((x) => x !== id))}
      />
    </div>
  );
}
