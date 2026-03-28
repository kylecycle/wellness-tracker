import pytest


@pytest.fixture
def user_id(client) -> int:
    resp = client.post("/api/users", json={"name": "Alice"})
    return resp.json()["id"]


def test_list_medications_empty(client, user_id):
    response = client.get(f"/api/users/{user_id}/medications")
    assert response.status_code == 200
    assert response.json() == []


def test_create_medication(client, user_id):
    response = client.post(
        f"/api/users/{user_id}/medications", json={"name": "Vitamin D"}
    )
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Vitamin D"
    assert data["is_active"] is True
    assert data["user_id"] == user_id


def test_deactivate_medication(client, user_id):
    med_resp = client.post(
        f"/api/users/{user_id}/medications", json={"name": "Aspirin"}
    )
    med_id = med_resp.json()["id"]
    response = client.patch(
        f"/api/users/{user_id}/medications/{med_id}", json={"is_active": False}
    )
    assert response.status_code == 200
    assert response.json()["is_active"] is False


def test_deactivated_medication_excluded_from_active_list(client, user_id):
    med_resp = client.post(
        f"/api/users/{user_id}/medications", json={"name": "Aspirin"}
    )
    med_id = med_resp.json()["id"]
    client.patch(
        f"/api/users/{user_id}/medications/{med_id}", json={"is_active": False}
    )
    response = client.get(f"/api/users/{user_id}/medications?active_only=true")
    assert response.status_code == 200
    assert all(m["is_active"] for m in response.json())


def test_deactivated_medication_still_in_full_list(client, user_id):
    med_resp = client.post(
        f"/api/users/{user_id}/medications", json={"name": "Aspirin"}
    )
    med_id = med_resp.json()["id"]
    client.patch(
        f"/api/users/{user_id}/medications/{med_id}", json={"is_active": False}
    )
    response = client.get(f"/api/users/{user_id}/medications")
    assert response.status_code == 200
    assert any(m["id"] == med_id for m in response.json())


def test_medication_for_wrong_user(client):
    user1 = client.post("/api/users", json={"name": "Alice"}).json()["id"]
    user2 = client.post("/api/users", json={"name": "Bob"}).json()["id"]
    med_resp = client.post(
        f"/api/users/{user1}/medications", json={"name": "Vitamin D"}
    )
    med_id = med_resp.json()["id"]
    # User2 cannot modify user1's medication
    response = client.patch(
        f"/api/users/{user2}/medications/{med_id}", json={"name": "New Name"}
    )
    assert response.status_code == 404


def test_medication_unknown_user(client):
    response = client.post("/api/users/999/medications", json={"name": "X"})
    assert response.status_code == 404
