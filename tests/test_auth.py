def test_login_success(client):
    resp = client.post(
        "/api/auth/login",
        data={"username": "admin", "password": "admin123"},
    )
    assert resp.status_code == 200
    body = resp.json()
    assert "access_token" in body
    assert body["token_type"] == "bearer"


def test_login_wrong_password(client):
    resp = client.post(
        "/api/auth/login",
        data={"username": "admin", "password": "wrong"},
    )
    assert resp.status_code == 401


def test_login_nonexistent_user(client):
    resp = client.post(
        "/api/auth/login",
        data={"username": "ghost", "password": "nope"},
    )
    assert resp.status_code == 401


def test_protected_endpoint_without_token(client):
    resp = client.get("/api/admin/users")
    assert resp.status_code == 401
