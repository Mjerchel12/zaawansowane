def test_register_and_login(client):
    r = client.post("/register", json={"username": "alice", "password": "pw123456"})
    assert r.status_code == 201
    assert r.json()["username"] == "alice"
    assert "hashed_password" not in r.json()  # nie wycieka hasło

    r = client.post("/token", data={"username": "alice", "password": "pw123456"})
    assert r.status_code == 200
    body = r.json()
    assert "access_token" in body
    assert body["token_type"] == "bearer"


def test_register_duplicate_username(client):
    client.post("/register", json={"username": "bob", "password": "pw123456"})
    r = client.post("/register", json={"username": "bob", "password": "other123"})
    assert r.status_code == 400


def test_register_short_password(client):
    r = client.post("/register", json={"username": "dave", "password": "abc"})
    assert r.status_code == 422  # walidacja Pydantic


def test_login_wrong_password(client):
    client.post("/register", json={"username": "carol", "password": "correct1"})
    r = client.post("/token", data={"username": "carol", "password": "wrong1"})
    assert r.status_code == 401


def test_login_nonexistent_user(client):
    r = client.post("/token", data={"username": "ghost", "password": "x"})
    assert r.status_code == 401


def test_protected_endpoint_without_token(client, sample_movie):
    r = client.delete("/movies/1")
    assert r.status_code == 401


def test_protected_endpoint_with_invalid_token(client, sample_movie):
    r = client.delete(
        "/movies/1",
        headers={"Authorization": "Bearer invalid.token.here"},
    )
    assert r.status_code == 401


def test_protected_endpoint_with_valid_token(client, auth_headers, sample_movie):
    r = client.delete("/movies/1", headers=auth_headers)
    assert r.status_code == 204