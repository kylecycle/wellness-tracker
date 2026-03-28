import pytest


@pytest.fixture
def user_id(client) -> int:
    return client.post("/api/users", json={"name": "Alice"}).json()["id"]


@pytest.fixture
def med_id(client, user_id) -> int:
    return client.post(
        f"/api/users/{user_id}/medications", json={"name": "Vitamin D"}
    ).json()["id"]


@pytest.fixture
def item_def_id(client, user_id) -> int:
    return client.post(
        f"/api/users/{user_id}/custom-item-definitions", json={"name": "Exercise"}
    ).json()["id"]


def test_get_entry_none(client, user_id):
    response = client.get(f"/api/users/{user_id}/entries?entry_date=2026-03-01")
    assert response.status_code == 200
    assert response.json() is None


def test_create_entry(client, user_id):
    response = client.post(
        f"/api/users/{user_id}/entries",
        json={"date": "2026-03-01", "mood": "HAPPY", "activity_level": "ACTIVE"},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["date"] == "2026-03-01"
    assert data["mood"] == "HAPPY"
    assert data["activity_level"] == "ACTIVE"
    assert data["medication_logs"] == []
    assert data["custom_item_logs"] == []


def test_duplicate_entry_returns_409(client, user_id):
    client.post(
        f"/api/users/{user_id}/entries",
        json={"date": "2026-03-01"},
    )
    response = client.post(
        f"/api/users/{user_id}/entries",
        json={"date": "2026-03-01"},
    )
    assert response.status_code == 409


def test_update_entry(client, user_id):
    client.post(f"/api/users/{user_id}/entries", json={"date": "2026-03-01"})
    response = client.patch(
        f"/api/users/{user_id}/entries/2026-03-01",
        json={"mood": "VERY_HAPPY", "journal": "Great day!"},
    )
    assert response.status_code == 200
    data = response.json()
    assert data["mood"] == "VERY_HAPPY"
    assert data["journal"] == "Great day!"


def test_update_nonexistent_entry(client, user_id):
    response = client.patch(
        f"/api/users/{user_id}/entries/2026-03-01", json={"mood": "HAPPY"}
    )
    assert response.status_code == 404


def test_set_medication_taken(client, user_id, med_id):
    client.post(f"/api/users/{user_id}/entries", json={"date": "2026-03-01"})
    response = client.patch(
        f"/api/users/{user_id}/entries/2026-03-01/medications/{med_id}",
        json={"taken": True},
    )
    assert response.status_code == 200
    assert response.json()["taken"] is True


def test_medication_log_appears_in_entry(client, user_id, med_id):
    client.post(f"/api/users/{user_id}/entries", json={"date": "2026-03-01"})
    client.patch(
        f"/api/users/{user_id}/entries/2026-03-01/medications/{med_id}",
        json={"taken": True},
    )
    response = client.get(f"/api/users/{user_id}/entries?entry_date=2026-03-01")
    assert response.status_code == 200
    logs = response.json()["medication_logs"]
    assert len(logs) == 1
    assert logs[0]["medication_id"] == med_id
    assert logs[0]["taken"] is True


def test_set_medication_taken_idempotent(client, user_id, med_id):
    client.post(f"/api/users/{user_id}/entries", json={"date": "2026-03-01"})
    client.patch(
        f"/api/users/{user_id}/entries/2026-03-01/medications/{med_id}",
        json={"taken": True},
    )
    response = client.patch(
        f"/api/users/{user_id}/entries/2026-03-01/medications/{med_id}",
        json={"taken": False},
    )
    assert response.status_code == 200
    assert response.json()["taken"] is False


def test_add_custom_item_log(client, user_id, item_def_id):
    client.post(f"/api/users/{user_id}/entries", json={"date": "2026-03-01"})
    response = client.post(
        f"/api/users/{user_id}/entries/2026-03-01/custom-items",
        json={"custom_item_definition_id": item_def_id, "completed": True},
    )
    assert response.status_code == 201
    data = response.json()
    assert data["completed"] is True
    assert data["custom_item_definition_id"] == item_def_id


def test_update_custom_item_log(client, user_id, item_def_id):
    client.post(f"/api/users/{user_id}/entries", json={"date": "2026-03-01"})
    log_resp = client.post(
        f"/api/users/{user_id}/entries/2026-03-01/custom-items",
        json={"custom_item_definition_id": item_def_id, "completed": False},
    )
    log_id = log_resp.json()["id"]
    response = client.patch(
        f"/api/users/{user_id}/entries/2026-03-01/custom-items/{log_id}",
        json={"completed": True},
    )
    assert response.status_code == 200
    assert response.json()["completed"] is True


def test_entry_invalid_mood(client, user_id):
    response = client.post(
        f"/api/users/{user_id}/entries",
        json={"date": "2026-03-01", "mood": "FANTASTIC"},
    )
    assert response.status_code == 422


def test_create_entry_with_sleep_quality(client, user_id):
    response = client.post(
        f"/api/users/{user_id}/entries",
        json={"date": "2026-03-01", "sleep_quality": "GOOD"},
    )
    assert response.status_code == 201
    assert response.json()["sleep_quality"] == "GOOD"


def test_update_entry_sleep_quality(client, user_id):
    client.post(f"/api/users/{user_id}/entries", json={"date": "2026-03-01"})
    response = client.patch(
        f"/api/users/{user_id}/entries/2026-03-01",
        json={"sleep_quality": "EXCELLENT"},
    )
    assert response.status_code == 200
    assert response.json()["sleep_quality"] == "EXCELLENT"


def test_entry_invalid_sleep_quality(client, user_id):
    response = client.post(
        f"/api/users/{user_id}/entries",
        json={"date": "2026-03-01", "sleep_quality": "PERFECT"},
    )
    assert response.status_code == 422


def test_medication_log_includes_name(client, user_id, med_id):
    client.post(f"/api/users/{user_id}/entries", json={"date": "2026-03-01"})
    client.patch(
        f"/api/users/{user_id}/entries/2026-03-01/medications/{med_id}",
        json={"taken": True},
    )
    data = client.get(f"/api/users/{user_id}/entries?entry_date=2026-03-01").json()
    log = data["medication_logs"][0]
    assert log["medication_name"] == "Vitamin D"
    assert log["taken"] is True


def test_delete_entry(client, user_id):
    client.post(f"/api/users/{user_id}/entries", json={"date": "2026-03-01"})
    response = client.delete(f"/api/users/{user_id}/entries/2026-03-01")
    assert response.status_code == 204
    assert client.get(f"/api/users/{user_id}/entries?entry_date=2026-03-01").json() is None


def test_delete_nonexistent_entry(client, user_id):
    response = client.delete(f"/api/users/{user_id}/entries/2026-03-01")
    assert response.status_code == 404
