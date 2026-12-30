from tests.test_learning import auth_headers


def lesson_for_user(client, headers):
    path = client.get("/api/learning/paths/python-fondamentaux", headers=headers).json()
    lesson_id = path["courses"][0]["modules"][0]["lessons"][0]["id"]
    return client.get(f"/api/learning/lessons/{lesson_id}", headers=headers).json()


def test_summary_tracks_streak_and_first_badge(client):
    headers = auth_headers(client)
    lesson = lesson_for_user(client, headers)

    client.post(f"/api/learning/lessons/{lesson['id']}/complete", headers=headers)
    summary = client.get("/api/gamification/summary", headers=headers)

    assert summary.status_code == 200
    data = summary.json()
    assert data["total_xp"] == 10
    assert data["level"]["name"] == "Beginner"
    assert data["current_streak"] == 1
    assert data["hearts"] == 5
    assert len(data["badges"]) == 8
    first_lesson = next(badge for badge in data["badges"] if badge["slug"] == "first_lesson")
    assert first_lesson["awarded"] is True


def test_daily_challenge_rewards_are_idempotent(client):
    headers = auth_headers(client)
    challenges = client.get("/api/gamification/challenges", headers=headers).json()
    assert len(challenges) == 3
    challenge = challenges[0]

    first = client.post(f"/api/gamification/challenges/{challenge['slug']}/claim", headers=headers)
    assert first.status_code == 200
    assert first.json()["xp_awarded"] == 50
    assert first.json()["gems_awarded"] == 5

    repeated = client.post(f"/api/gamification/challenges/{challenge['slug']}/claim", headers=headers)
    assert repeated.json()["xp_awarded"] == 0
    assert repeated.json()["gems_awarded"] == 0
    assert repeated.json()["total_xp"] == first.json()["total_xp"]
    assert repeated.json()["total_gems"] == 5


def test_timezone_validation_and_update(client):
    headers = auth_headers(client)

    invalid = client.patch("/api/gamification/timezone", headers=headers, json={"timezone": "Not/AZone"})
    assert invalid.status_code == 400

    updated = client.patch("/api/gamification/timezone", headers=headers, json={"timezone": "Africa/Abidjan"})
    assert updated.status_code == 200
    assert updated.json()["timezone"] == "Africa/Abidjan"


def test_friends_leaderboard_contains_friend(client):
    headers = auth_headers(client)
    lesson = lesson_for_user(client, headers)
    client.post(f"/api/learning/lessons/{lesson['id']}/complete", headers=headers)

    client.post(
        "/api/auth/register",
        json={"email": "friend@example.com", "username": "friend", "password": "password123"},
    )
    login = client.post(
        "/api/auth/login",
        json={"email": "friend@example.com", "password": "password123"},
    )
    friend_headers = {"Authorization": f"Bearer {login.json()['access_token']}"}

    added = client.post("/api/gamification/friends/python_learner", headers=friend_headers)
    assert added.status_code == 200

    leaderboard = client.get("/api/gamification/leaderboards?period=friends", headers=friend_headers)
    assert leaderboard.status_code == 200
    usernames = {entry["username"] for entry in leaderboard.json()["entries"]}
    assert usernames == {"python_learner", "friend"}
    assert leaderboard.json()["entries"][0]["username"] == "python_learner"
