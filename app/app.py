import os
import socket
from datetime import datetime, timezone
from flask import Flask, jsonify, render_template_string, request

app = Flask(__name__)

APP_VERSION = os.getenv("APP_VERSION", "v1.0.0")
APP_ENV = os.getenv("APP_ENV", "production")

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
            max-width: 640px;
            width: 100%;
            box-shadow: 0 10px 25px rgba(0, 0, 0, 0.35);
        }
        h1 {
            margin-top: 0;
            color: #38bdf8;
            font-size: 1.5rem;
        }
        .badge {
            display: inline-block;
            background: #065f46;
            color: #6ee7b7;
            padding: 0.25rem 0.65rem;
            border-radius: 999px;
            font-size: 0.85rem;
            font-weight: 600;
            margin-bottom: 1rem;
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
            width: 40%;
            font-weight: 500;
        }
        code {
            background: #0f172a;
            padding: 0.15rem 0.4rem;
            border-radius: 4px;
            color: #f8fafc;
        }
    </style>
</head>
<body>
    <div class="card">
        <span class="badge">Amazon ECS Fargate · Multi-AZ</span>
        <h1>Containerized Web Application</h1>
        <p>Load-balanced behind Application Load Balancer (ALB) in <code>{{ region }}</code>.</p>
        <table>
            <tr><th>Hostname / Container ID</th><td><code>{{ hostname }}</code></td></tr>
            <tr><th>Container IP</th><td><code>{{ host_ip }}</code></td></tr>
            <tr><th>App Version</th><td><code>{{ version }}</code></td></tr>
            <tr><th>Environment</th><td><code>{{ environment }}</code></td></tr>
            <tr><th>Timestamp (UTC)</th><td><code>{{ timestamp }}</code></td></tr>
        </table>
    </div>
</body>
</html>
"""


def get_runtime_info() -> dict:
    """Collect container identity and runtime metadata for ALB routing verification."""
    hostname = socket.gethostname()
    try:
        host_ip = socket.gethostbyname(hostname)
    except OSError:
        host_ip = "unknown"

    return {
        "status": "ok",
        "hostname": hostname,
        "container_id": hostname,
        "host_ip": host_ip,
        "version": APP_VERSION,
        "environment": APP_ENV,
        "region": os.getenv("AWS_REGION", os.getenv("AWS_DEFAULT_REGION", "us-east-1")),
        "timestamp": datetime.now(timezone.utc).isoformat(),
    }


@app.route("/", methods=["GET"])
def index():
    """Main endpoint showing container hostname/ID to verify ALB load balancing & failover."""
    info = get_runtime_info()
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
                "container_id": info["container_id"],
                "version": info["version"],
                "timestamp": info["timestamp"],
            }
        ),
        200,
    )


if __name__ == "__main__":
    port = int(os.getenv("PORT", "5000"))
    app.run(host="0.0.0.0", port=port)
