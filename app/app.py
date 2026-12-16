import json
import os
import socket
import time
import urllib.error
import urllib.request
from datetime import datetime, timezone
from flask import Flask, g, jsonify, render_template_string, request

app = Flask(__name__)

APP_VERSION = os.getenv("APP_VERSION", "v1.0.0")
APP_ENV = os.getenv("APP_ENV", "production")

# Cache static ECS task metadata after first successful fetch so load tests stay fast.
_ECS_METADATA_CACHE: dict | None = None

HTML_TEMPLATE = """<!DOCTYPE html>
<html lang="en">
<head>
    <meta charset="UTF-8" />
    <meta name="viewport" content="width=device-width, initial-scale=1.0" />
    <title>ECS Fargate Web Application</title>
    <style>
        body {
            font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
            background: #0f172a;
            color: #e2e8f0;
            margin: 0;
            padding: 2rem;
            display: flex;
            justify-content: center;
            align-items: center;
            min-height: 100vh;
            box-sizing: border-box;
        }
        .card {
            background: #1e293b;
            border: 1px solid #334155;
            border-radius: 12px;
            padding: 2rem;
            max-width: 680px;
            width: 100%;
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.35);
        }
        h1 {
            margin-top: 0;
            margin-bottom: 0.5rem;
            color: #38bdf8;
            font-size: 1.5rem;
        }
        .badges {
            display: flex;
            flex-wrap: wrap;
            gap: 0.5rem;
            margin-bottom: 1rem;
        }
        .badge {
            display: inline-block;
            background: #065f46;
            color: #6ee7b7;
            padding: 0.25rem 0.65rem;
            border-radius: 999px;
            font-size: 0.85rem;
            font-weight: 600;
        }
        .badge-az {
            background: #1e3a8a;
            color: #93c5fd;
        }
        table {
            width: 100%;
            border-collapse: collapse;
            margin-top: 1rem;
        }
        th, td {
            text-align: left;
            padding: 0.65rem 0.5rem;
            border-bottom: 1px solid #334155;
        }
        th {
            color: #94a3b8;
            width: 42%;
            font-weight: 500;
        }
        code {
            background: #0f172a;
            padding: 0.15rem 0.4rem;
            border-radius: 4px;
            color: #f8fafc;
            word-break: break-all;
        }
        .hint {
            margin-top: 1.25rem;
            font-size: 0.85rem;
            color: #94a3b8;
        }
    </style>
</head>
<body>
    <div class="card">
        <div class="badges">
            <span class="badge">Amazon ECS Fargate · Multi-AZ</span>
            <span class="badge badge-az">AZ: {{ availability_zone }}</span>
        </div>
        <h1>Containerized Web Application</h1>
        <p>Load-balanced behind Application Load Balancer (ALB) in <code>{{ region }}</code>.</p>
        <table>
            <tr><th>Hostname / Container ID</th><td><code>{{ hostname }}</code></td></tr>
            <tr><th>Container IP</th><td><code>{{ container_ip }}</code></td></tr>
            <tr><th>Availability Zone</th><td><code>{{ availability_zone }}</code></td></tr>
            <tr><th>ECS Task ID</th><td><code>{{ task_id }}</code></td></tr>
            <tr><th>Response Time</th><td><code>{{ response_time_ms }} ms</code></td></tr>
            <tr><th>App Version</th><td><code>{{ version }}</code></td></tr>
            <tr><th>Environment</th><td><code>{{ environment }}</code></td></tr>
            <tr><th>Timestamp (UTC)</th><td><code>{{ timestamp }}</code></td></tr>
        </table>
        <p class="hint">Press <strong>F5</strong> to refresh and verify ALB routing across tasks in <code>us-east-1a</code> and <code>us-east-1b</code>.</p>
    </div>
</body>
</html>
"""


def _fetch_json(url: str, timeout: float = 0.5) -> dict:
    """Fetch JSON from an HTTP endpoint with a short timeout."""
    req = urllib.request.Request(url, method="GET")
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        return json.loads(resp.read().decode("utf-8"))


def get_ecs_metadata() -> dict:
    """Query ECS Task Metadata Endpoint v4 when running on ECS Fargate."""
    global _ECS_METADATA_CACHE
    if _ECS_METADATA_CACHE is not None:
        return _ECS_METADATA_CACHE

    metadata_uri = os.getenv("ECS_CONTAINER_METADATA_URI_V4", "").rstrip("/")
    if not metadata_uri:
        return {}

    result: dict = {}
    try:
        task_meta = _fetch_json(f"{metadata_uri}/task")
        if task_meta.get("AvailabilityZone"):
            result["availability_zone"] = task_meta["AvailabilityZone"]
        task_arn = task_meta.get("TaskARN", "")
        if task_arn:
            result["task_id"] = task_arn.rsplit("/", 1)[-1]
    except (urllib.error.URLError, TimeoutError, ValueError, OSError):
        pass

    try:
        container_meta = _fetch_json(metadata_uri)
        networks = container_meta.get("Networks") or []
        if networks and networks[0].get("IPv4Addresses"):
            result["container_ip"] = networks[0]["IPv4Addresses"][0]
    except (urllib.error.URLError, TimeoutError, ValueError, OSError):
        pass

    if result:
        _ECS_METADATA_CACHE = result
    return result


def get_runtime_info() -> dict:
    """Collect container identity, ECS metadata, and runtime info."""
    hostname = socket.gethostname()
    try:
        fallback_ip = socket.gethostbyname(hostname)
    except OSError:
        fallback_ip = "unknown"

    ecs_meta = get_ecs_metadata()
    region = os.getenv("AWS_REGION", os.getenv("AWS_DEFAULT_REGION", "us-east-1"))
    availability_zone = ecs_meta.get(
        "availability_zone",
        os.getenv("AWS_AVAILABILITY_ZONE", "local"),
    )

    return {
        "status": "ok",
        "hostname": hostname,
        "container_id": hostname,
        "container_ip": ecs_meta.get("container_ip", fallback_ip),
        "host_ip": ecs_meta.get("container_ip", fallback_ip),
        "availability_zone": availability_zone,
        "task_id": ecs_meta.get("task_id", "local"),
        "version": APP_VERSION,
        "environment": APP_ENV,
        "region": region,
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


def get_response_time_ms() -> float:
    """Compute elapsed request processing time in milliseconds."""
    start = getattr(g, "request_start", None)
    if start is None:
        return 0.0
    return round((time.perf_counter() - start) * 1000, 3)


@app.before_request
def start_timer():
    """Record high-resolution timestamp before handling each request."""
    g.request_start = time.perf_counter()


@app.after_request
def attach_timing_header(response):
    """Attach server processing duration header for curl/load-test verification."""
    response.headers["X-Response-Time-Ms"] = str(get_response_time_ms())
    return response


@app.route("/", methods=["GET"])
def index():
    """Main endpoint displaying container ID, IP, AZ, and response time."""
    info = get_runtime_info()
    info["response_time_ms"] = get_response_time_ms()
    if request.args.get("format") == "json" or "application/json" in request.headers.get("Accept", ""):
        return jsonify(info), 200
    return render_template_string(HTML_TEMPLATE, **info), 200


@app.route("/health", methods=["GET"])
def health():
    """ALB Target Group and container health check endpoint."""
    info = get_runtime_info()
    return (
        jsonify(
            {
                "status": "healthy",
                "hostname": info["hostname"],
                "availability_zone": info["availability_zone"],
                "version": info["version"],
                "timestamp": info["timestamp"],
            }
        ),
        200,
    )


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
