def test_admin_can_list_users(client, admin_headers):
    resp = client.get("/api/admin/users", headers=admin_headers)
    assert resp.status_code == 200
    assert isinstance(resp.json(), list)


def test_employee_cannot_list_users(client, employee_headers):
    resp = client.get("/api/admin/users", headers=employee_headers)
    assert resp.status_code == 403


def test_admin_can_create_user(client, admin_headers):
    resp = client.post(
        "/api/admin/users",
        headers=admin_headers,
        json={
            "username": "newuser",
            "email": "new@test.com",
            "password": "pass123",
            "role": "employee",
        },
    )
    assert resp.status_code == 201
    assert resp.json()["username"] == "newuser"


def test_employee_cannot_create_user(client, employee_headers):
    resp = client.post(
        "/api/admin/users",
        headers=employee_headers,
        json={
            "username": "hack",
            "email": "hack@test.com",
            "password": "pass",
            "role": "admin",
        },
    )
    assert resp.status_code == 403


def test_duplicate_username_rejected(client, admin_headers):
    resp = client.post(
        "/api/admin/users",
        headers=admin_headers,
        json={
            "username": "admin",
            "email": "other@test.com",
            "password": "pass",
        },
    )
    assert resp.status_code == 409


def test_admin_can_deactivate_user(client, admin_headers):
    create = client.post(
        "/api/admin/users",
        headers=admin_headers,
        json={
            "username": "todelete",
            "email": "del@test.com",
            "password": "pass",
        },
    )
    user_id = create.json()["id"]
    resp = client.delete(f"/api/admin/users/{user_id}", headers=admin_headers)
    assert resp.status_code == 204
