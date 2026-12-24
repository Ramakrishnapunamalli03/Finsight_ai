async function request(path, options = {}) {
  const res = await fetch(`/api${path}`, options);
  if (!res.ok) {
    let detail = res.statusText;
    try {
      detail = (await res.json()).detail ?? detail;
    } catch {}
    throw new Error(typeof detail === "string" ? detail : JSON.stringify(detail));
  }
  return res.status === 204 ? null : res.json();
}

const json = (method, body) => ({
  method,
  headers: { "Content-Type": "application/json" },
  body: JSON.stringify(body),
});

export const api = {
  listDocuments: () => request("/documents"),
  uploadDocuments: (files) => {
    const form = new FormData();
    files.forEach((f) => form.append("files", f));
    return request("/documents", { method: "POST", body: form });
  },
  deleteDocument: (id) => request(`/documents/${id}`, { method: "DELETE" }),
  reindexDocument: (id) => request(`/documents/${id}/reindex`, { method: "POST" }),

  listConversations: () => request("/conversations"),
  createConversation: () => request("/conversations", { method: "POST" }),
  getConversation: (id) => request(`/conversations/${id}`),
  renameConversation: (id, title) => request(`/conversations/${id}`, json("PATCH", { title })),
  deleteConversation: (id) => request(`/conversations/${id}`, { method: "DELETE" }),

  chat: (question, conversationId, documentIds) =>
    request("/chat", json("POST", {
      question,
      conversation_id: conversationId,
      document_ids: documentIds?.length ? documentIds : null,
    })),
};
