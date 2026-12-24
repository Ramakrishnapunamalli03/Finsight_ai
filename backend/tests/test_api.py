from fastapi.testclient import TestClient

from app.main import app


def test_flow():
    with TestClient(app) as c:
        assert c.get("/health").status_code == 200

        r = c.post("/api/documents", files=[("files", ("a.txt", b"hello revenue", "text/plain"))])
        assert r.status_code == 201, r.text
        doc = r.json()[0]
        assert c.get(f"/api/documents/{doc['id']}").json()["status"] in {"uploaded", "processing", "ready"}
        bad = c.post("/api/documents", files=[("files", ("a.exe", b"x", "application/octet-stream"))])
        assert bad.status_code == 415

        r = c.post("/api/chat", json={"question": "What is revenue?"})
        assert r.status_code == 200, r.text
        cid = r.json()["conversation_id"]
        conv = c.get(f"/api/conversations/{cid}").json()
        assert [m["role"] for m in conv["messages"]] == ["user", "assistant"]
        assert c.patch(f"/api/conversations/{cid}", json={"title": "T"}).json()["title"] == "T"

        assert c.delete(f"/api/conversations/{cid}").status_code == 204
        assert c.delete(f"/api/documents/{doc['id']}").status_code == 204
        assert c.get(f"/api/documents/{doc['id']}").status_code == 404
