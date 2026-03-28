def _import(client, payload):
    return client.post("/api/config/import", json=payload)


def test_import_creates_family_user_medications(client):
    response = _import(client, {
        "families": [{
            "name": "Smiths",
            "users": [{
                "name": "Alice",
                "medications": [{"name": "Vitamin D"}, {"name": "Aspirin"}],
                "custom_items": [{"name": "Exercise"}],
            }]
        }]
    })
    assert response.status_code == 200
    stats = response.json()
    assert stats["families"] == 1
    assert stats["users"] == 1
    assert stats["medications"] == 2
    assert stats["custom_items"] == 1

    # Verify user and meds exist
    users = client.get("/api/users").json()
    assert len(users) == 1
    user_id = users[0]["id"]
    meds = client.get(f"/api/users/{user_id}/medications").json()
    assert len(meds) == 2


def test_import_idempotent(client):
    payload = {
        "families": [{
            "name": "Smiths",
            "users": [{"name": "Alice", "medications": [{"name": "Vitamin D"}]}]
        }]
    }
    _import(client, payload)
    response = _import(client, payload)
    assert response.status_code == 200
    stats = response.json()
    # Nothing new should be created on second import
    assert stats["families"] == 0
    assert stats["users"] == 0
    assert stats["medications"] == 0

    users = client.get("/api/users").json()
    assert len(users) == 1


def test_import_empty(client):
    response = _import(client, {"families": []})
    assert response.status_code == 200


def test_import_invalid_payload(client):
    response = client.post("/api/config/import", json={"families": [{"users": []}]})
    assert response.status_code == 422  # missing name


def test_import_multiple_families(client):
    response = _import(client, {
        "families": [
            {"name": "Smiths", "users": [{"name": "Alice"}]},
            {"name": "Joneses", "users": [{"name": "Bob"}]},
        ]
    })
    assert response.status_code == 200
    stats = response.json()
    assert stats["families"] == 2
    assert stats["users"] == 2
