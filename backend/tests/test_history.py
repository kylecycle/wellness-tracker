import pytest


@pytest.fixture
def user_id(client) -> int:
    return client.post("/api/users", json={"name": "Alice"}).json()["id"]


def _create_entry(client, user_id, date_str, mood=None, activity=None):
    payload = {"date": date_str}
    if mood:
        payload["mood"] = mood
    if activity:
        payload["activity_level"] = activity
    return client.post(f"/api/users/{user_id}/entries", json=payload)


def test_daily_history_empty(client, user_id):
    response = client.get(
        f"/api/users/{user_id}/history/daily?start=2026-03-01&end=2026-03-07"
    )
    assert response.status_code == 200
    assert response.json() == []


def test_daily_history_returns_entries_in_range(client, user_id):
    _create_entry(client, user_id, "2026-03-01", mood="HAPPY")
    _create_entry(client, user_id, "2026-03-02", mood="NEUTRAL")
    _create_entry(client, user_id, "2026-03-10", mood="SICK")  # outside range

    response = client.get(
        f"/api/users/{user_id}/history/daily?start=2026-03-01&end=2026-03-07"
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    assert data[0]["date"] == "2026-03-01"
    assert data[1]["date"] == "2026-03-02"


def test_weekly_history_averages(client, user_id):
    # Week of 2026-03-02 (Mon)
    _create_entry(client, user_id, "2026-03-02", mood="HAPPY", activity="ACTIVE")       # 4,4
    _create_entry(client, user_id, "2026-03-03", mood="VERY_HAPPY", activity="VERY_ACTIVE")  # 5,5

    response = client.get(
        f"/api/users/{user_id}/history/weekly?start=2026-03-02&end=2026-03-08"
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 1
    assert data[0]["avg_mood"] == pytest.approx(4.5)
    assert data[0]["avg_activity"] == pytest.approx(4.5)


def test_weekly_history_no_mood_data(client, user_id):
    _create_entry(client, user_id, "2026-03-02")  # no mood or activity

    response = client.get(
        f"/api/users/{user_id}/history/weekly?start=2026-03-02&end=2026-03-08"
    )
    data = response.json()
    assert len(data) == 1
    assert data[0]["avg_mood"] is None
    assert data[0]["avg_activity"] is None


def test_monthly_history(client, user_id):
    # March 2026 — populate 2 different weeks
    _create_entry(client, user_id, "2026-03-02", mood="HAPPY", activity="NORMAL")    # week 10
    _create_entry(client, user_id, "2026-03-09", mood="NEUTRAL", activity="LAZY")    # week 11

    response = client.get(
        f"/api/users/{user_id}/history/monthly?year=2026&month=3"
    )
    assert response.status_code == 200
    data = response.json()
    assert len(data) == 2
    # Week with HAPPY(4)/NORMAL(3)
    week_10 = next(d for d in data if d["week_number"] == 10)
    assert week_10["avg_mood"] == pytest.approx(4.0)
    assert week_10["avg_activity"] == pytest.approx(3.0)


def test_history_unknown_user(client):
    response = client.get(
        "/api/users/999/history/daily?start=2026-03-01&end=2026-03-07"
    )
    assert response.status_code == 404
