import io


def test_upload_document(client, admin_headers):
    file = io.BytesIO(b"This is a sample HR policy about remote work.")
    resp = client.post(
        "/api/admin/documents",
        headers=admin_headers,
        data={"title": "Remote Work Policy", "category": "policy"},
        files={"file": ("policy.txt", file, "text/plain")},
    )
    assert resp.status_code == 201
    body = resp.json()
    assert body["title"] == "Remote Work Policy"
    assert body["category"] == "policy"


def test_employee_cannot_upload(client, employee_headers):
    file = io.BytesIO(b"Sneaky upload attempt.")
    resp = client.post(
        "/api/admin/documents",
        headers=employee_headers,
        data={"title": "Bad"},
        files={"file": ("bad.txt", file, "text/plain")},
    )
    assert resp.status_code == 403


def test_list_documents(client, admin_headers):
    resp = client.get("/api/admin/documents", headers=admin_headers)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_delete_nonexistent_document(client, admin_headers):
    resp = client.delete("/api/admin/documents/9999", headers=admin_headers)
    assert resp.status_code == 404
