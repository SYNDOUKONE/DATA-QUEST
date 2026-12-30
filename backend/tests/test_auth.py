def register_user(client, email="learner@example.com", username="learner"):
    return client.post(
        "/api/auth/register",
        json={"email": email, "username": username, "password": "password123"},
    )


def test_register_login_and_read_profile(client):
    registered = register_user(client)
    assert registered.status_code == 201
    assert registered.json()["email"] == "learner@example.com"
    assert "hashed_password" not in registered.json()

    login = client.post(
        "/api/auth/login",
        json={"email": "learner@example.com", "password": "password123"},
    )
    assert login.status_code == 200
    token = login.json()["access_token"]
    assert login.json()["user"]["username"] == "learner"

    profile = client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert profile.status_code == 200
    assert profile.json()["email"] == "learner@example.com"


def test_duplicate_registration_is_rejected(client):
    assert register_user(client).status_code == 201

    duplicate = register_user(client, email="other@example.com")
    assert duplicate.status_code == 400


def test_invalid_login_is_rejected(client):
    register_user(client)

    response = client.post(
        "/api/auth/login",
        json={"email": "learner@example.com", "password": "wrong-password"},
    )
    assert response.status_code == 401


def test_profile_requires_a_valid_token(client):
    assert client.get("/api/auth/me").status_code == 401
    assert client.get("/api/auth/me", headers={"Authorization": "Bearer invalid"}).status_code == 401
