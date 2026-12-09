"""
Locust load-test scenario for Amazon ECS Fargate (Advanced Round).

Target requirement (Week 4):
  - >= 100 concurrent users for 10 minutes
  - Collect p50, p95, p99 latency and error rate while monitoring ECS/ALB in CloudWatch

Example headless run command:
  locust -f locustfile.py --headless -u 120 -r 10 -t 10m \
    --host http://<ALB_DNS_NAME> --csv=week4_loadtest --html=week4_loadtest.html
"""

from locust import HttpUser, between, task


class WebAppUser(HttpUser):
    """Simulates concurrent users hitting the Flask web app behind ALB."""

    wait_time = between(0.5, 1.5)

    @task(3)
    def get_index(self):
        """Request main page `/` and verify HTTP 200."""
        with self.client.get("/", name="/", catch_response=True) as response:
            if response.status_code != 200:
                response.failure(f"Expected 200 on /, got {response.status_code}")

    @task(1)
    def get_health(self):
        """Request health check `/health` and verify JSON healthy status."""
        with self.client.get("/health", name="/health", catch_response=True) as response:
            if response.status_code != 200:
                response.failure(f"Expected 200 on /health, got {response.status_code}")
                return
            try:
                payload = response.json()
                if payload.get("status") != "healthy":
                    response.failure(f"Unexpected health payload: {payload}")
            except ValueError as exc:
                response.failure(f"Invalid JSON on /health: {exc}")
