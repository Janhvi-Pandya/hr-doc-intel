import io


def _upload_doc(client, admin_headers, content: str, title: str):
    file = io.BytesIO(content.encode())
    client.post(
        "/api/admin/documents",
        headers=admin_headers,
        data={"title": title, "category": "policy"},
        files={"file": ("doc.txt", file, "text/plain")},
    )


def test_search_returns_results(client, admin_headers, employee_headers):
    _upload_doc(
        client,
        admin_headers,
        "Employees are entitled to 20 days of paid vacation per year.",
        "Vacation Policy",
    )
    resp = client.post(
        "/api/employee/search",
        headers=employee_headers,
        json={"query": "How many vacation days do I get?", "top_k": 3},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert "results" in body
    assert len(body["results"]) > 0


def test_search_empty_index(client, employee_headers):
    resp = client.post(
        "/api/employee/search",
        headers=employee_headers,
        json={"query": "anything"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["escalated"] is True


def test_search_without_auth(client):
    resp = client.post(
        "/api/employee/search",
        json={"query": "test"},
    )
    assert resp.status_code == 401


def test_health_check(client):
    resp = client.get("/health")
    assert resp.status_code == 200
    assert resp.json()["status"] == "healthy"
