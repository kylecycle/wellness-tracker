def test_list_users_empty(client):
    response = client.get("/api/users")
    assert response.status_code == 200
    assert response.json() == []


def test_create_user(client):
    response = client.post("/api/users", json={"name": "Alice"})
    assert response.status_code == 201
    data = response.json()
    assert data["name"] == "Alice"
    assert data["id"] == 1
    assert "family_id" in data


def test_create_multiple_users_same_family(client):
    client.post("/api/users", json={"name": "Alice"})
    client.post("/api/users", json={"name": "Bob"})
    response = client.get("/api/users")
    assert response.status_code == 200
    users = response.json()
    assert len(users) == 2
    # Both should share the same default family
    assert users[0]["family_id"] == users[1]["family_id"]


def test_update_user(client):
    create_resp = client.post("/api/users", json={"name": "Alice"})
    user_id = create_resp.json()["id"]
    response = client.patch(f"/api/users/{user_id}", json={"name": "Alicia"})
    assert response.status_code == 200
    assert response.json()["name"] == "Alicia"


def test_update_nonexistent_user(client):
    response = client.patch("/api/users/999", json={"name": "Ghost"})
    assert response.status_code == 404


def test_create_user_invalid_name(client):
    response = client.post("/api/users", json={"name": ""})
    assert response.status_code == 422


def test_delete_user(client):
    user_id = client.post("/api/users", json={"name": "Alice"}).json()["id"]
    response = client.delete(f"/api/users/{user_id}")
    assert response.status_code == 204
    users = client.get("/api/users").json()
    assert all(u["id"] != user_id for u in users)


def test_delete_user_cascades(client):
    user_id = client.post("/api/users", json={"name": "Alice"}).json()["id"]
    client.post(f"/api/users/{user_id}/medications", json={"name": "Aspirin"})
    client.post(f"/api/users/{user_id}/entries", json={"date": "2026-03-01", "mood": "HAPPY"})
    response = client.delete(f"/api/users/{user_id}")
    assert response.status_code == 204


def test_delete_nonexistent_user(client):
    response = client.delete("/api/users/999")
    assert response.status_code == 404
