def test_user_device_and_measurement_flow(client):
    user_response = client.post("/users", json={"name": "Alice"})
    assert user_response.status_code == 201
    user = user_response.json()
    assert user["id"] > 0
    assert user["name"] == "Alice"

    device_response = client.post(
        "/devices",
        json={"user_id": user["id"], "name": "accelerometer-1"},
    )
    assert device_response.status_code == 201
    device = device_response.json()
    assert device["id"] > 0
    assert device["user_id"] == user["id"]
    assert device["name"] == "accelerometer-1"

    measurement_response = client.post(
        f"/devices/{device['id']}/measurements",
        json={"x": 1.5, "y": -2.25, "z": 3.75},
    )
    assert measurement_response.status_code == 201
    measurement = measurement_response.json()
    assert measurement["device_id"] == device["id"]
    assert measurement["x"] == 1.5
    assert measurement["y"] == -2.25
    assert measurement["z"] == 3.75
    assert measurement["created_at"]


def test_measurement_rejects_unknown_device(client):
    response = client.post(
        "/devices/404/measurements",
        json={"x": 1.0, "y": 2.0, "z": 3.0},
    )

    assert response.status_code == 404
    assert response.json()["detail"] == "Device not found"


def test_user_analysis_returns_aggregate_and_per_device_statistics(client):
    user = client.post("/users", json={"name": "Bob"}).json()
    first_device = client.post("/devices", json={"user_id": user["id"], "name": "first"}).json()
    second_device = client.post("/devices", json={"user_id": user["id"], "name": "second"}).json()

    client.post(f"/devices/{first_device['id']}/measurements", json={"x": 1.0, "y": 10.0, "z": 100.0})
    client.post(f"/devices/{first_device['id']}/measurements", json={"x": 3.0, "y": 30.0, "z": 300.0})
    client.post(f"/devices/{second_device['id']}/measurements", json={"x": 5.0, "y": 50.0, "z": 500.0})

    task_response = client.post(f"/analysis/users/{user['id']}")
    assert task_response.status_code == 202
    task_id = task_response.json()["task_id"]

    result_response = client.get(f"/analysis/tasks/{task_id}")
    assert result_response.status_code == 200
    payload = result_response.json()
    assert payload["status"] == "success"
    assert payload["result"]["aggregate"]["x"] == {
        "min": 1.0,
        "max": 5.0,
        "count": 3,
        "sum": 9.0,
        "median": 3.0,
    }
    assert len(payload["result"]["devices"]) == 2


def test_device_analysis_supports_created_at_period_filter(client):
    user = client.post("/users", json={"name": "Carol"}).json()
    device = client.post("/devices", json={"user_id": user["id"], "name": "periodic"}).json()
    first = client.post(f"/devices/{device['id']}/measurements", json={"x": 1.0, "y": 1.0, "z": 1.0}).json()
    client.post(f"/devices/{device['id']}/measurements", json={"x": 9.0, "y": 9.0, "z": 9.0}).json()

    task_response = client.post(
        f"/analysis/devices/{device['id']}",
        params={"date_to": first["created_at"]},
    )
    task_id = task_response.json()["task_id"]

    result = client.get(f"/analysis/tasks/{task_id}").json()["result"]
    assert result["device_id"] == device["id"]
    assert result["statistics"]["x"] == {
        "min": 1.0,
        "max": 1.0,
        "count": 1,
        "sum": 1.0,
        "median": 1.0,
    }
