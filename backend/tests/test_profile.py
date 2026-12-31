from tests.test_auth import register_user


def login_headers(client, register=True):
    if register:
        register_user(client)
    login = client.post(
        "/api/auth/login",
        json={"email": "learner@example.com", "password": "password123"},
    )
    return {"Authorization": f"Bearer {login.json()['access_token']}"}


def test_new_accounts_have_a_default_avatar(client):
    registered = register_user(client)
    assert registered.status_code == 201
    assert registered.json()["avatar"] == {
        "style": "funny",
        "face": "smile",
        "color": "violet",
        "accessory": "none",
    }

    headers = login_headers(client, register=False)
    profile = client.get("/api/auth/me", headers=headers)
    assert profile.status_code == 200
    assert profile.json()["avatar"]["style"] == "funny"


def test_avatar_can_be_customized_and_updated_partially(client):
    headers = login_headers(client)
    updated = client.patch(
        "/api/profile/avatar",
        headers=headers,
        json={"style": "silly", "face": "cool", "color": "orange", "accessory": "hat"},
    )
    assert updated.status_code == 200
    assert updated.json()["avatar"] == {
        "style": "silly",
        "face": "cool",
        "color": "orange",
        "accessory": "hat",
    }

    partial = client.patch("/api/profile/avatar", headers=headers, json={"color": "blue"})
    assert partial.status_code == 200
    assert partial.json()["avatar"] == {
        "style": "silly",
        "face": "cool",
        "color": "blue",
        "accessory": "hat",
    }
    profile = client.get("/api/auth/me", headers=headers)
    assert profile.json()["avatar"]["color"] == "blue"


def test_avatar_validation_and_authentication(client):
    headers = login_headers(client)
    invalid = client.patch("/api/profile/avatar", headers=headers, json={"style": "invalid"})
    assert invalid.status_code == 422
    invalid_face = client.patch("/api/profile/avatar", headers=headers, json={"face": "invalid"})
    assert invalid_face.status_code == 422
    empty = client.patch("/api/profile/avatar", headers=headers, json={})
    assert empty.status_code == 400
    assert client.patch("/api/profile/avatar", json={"style": "serious"}).status_code == 401
