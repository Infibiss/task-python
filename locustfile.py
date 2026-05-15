from random import random, uniform
from uuid import uuid4

from locust import HttpUser, between, task


class DeviceAnalyticsUser(HttpUser):
    wait_time = between(0.1, 0.5)

    def on_start(self) -> None:
        suffix = uuid4().hex[:8]
        user_response = self.client.post("/users", json={"name": f"load-user-{suffix}"})
        user_response.raise_for_status()
        self.user_id = user_response.json()["id"]

        device_response = self.client.post(
            "/devices",
            json={"user_id": self.user_id, "name": f"load-device-{suffix}"},
        )
        device_response.raise_for_status()
        self.device_id = device_response.json()["id"]

    @task(8)
    def send_measurement(self) -> None:
        self.client.post(
            f"/devices/{self.device_id}/measurements",
            json={
                "x": uniform(-100.0, 100.0),
                "y": uniform(-100.0, 100.0),
                "z": uniform(-100.0, 100.0),
            },
            name="/devices/{device_id}/measurements",
        )

    @task(1)
    def analyze_device(self) -> None:
        self._start_and_poll(f"/analysis/devices/{self.device_id}", "/analysis/devices/{device_id}")

    @task(1)
    def analyze_user(self) -> None:
        self._start_and_poll(f"/analysis/users/{self.user_id}", "/analysis/users/{user_id}")

    def _start_and_poll(self, path: str, name: str) -> None:
        response = self.client.post(path, name=name)
        if response.status_code != 202:
            return
        task_id = response.json().get("task_id")
        if task_id and random() < 0.8:
            self.client.get(f"/analysis/tasks/{task_id}", name="/analysis/tasks/{task_id}")
