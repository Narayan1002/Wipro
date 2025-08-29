from flask import Flask, request, jsonify, make_response
from flask_cors import CORS
import requests
import os

app = Flask(__name__)
CORS(app, resources={r"/*": {"origins": ["http://localhost:4200", "http://127.0.0.1:4200", "http://localhost", "http://127.0.0.1"]}})

SERVICES = {
    "auth": os.getenv("AUTH_SERVICE_URL", "http://auth-service:5001"),
    "expense": os.getenv("EXPENSE_SERVICE_URL", "http://expense-service:5002"),
    "manager": os.getenv("MANAGER_SERVICE_URL", "http://manager-service:5003")
}

SERVICE_PREFIXES = {
    "auth": "auth",
    "expense": "expenses",
    "manager": "manager"
}

@app.route("/<service>", defaults={"path": ""}, methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"])
@app.route("/<service>/<path:path>", methods=["GET", "POST", "PUT", "DELETE", "OPTIONS"])
def proxy(service, path):
    if service not in SERVICES:
        return jsonify({"error": "Service not found"}), 404

    # Handle OPTIONS requests for CORS preflight
    if request.method == "OPTIONS":
        response = make_response()
        response.status_code = 200
        response.headers.add('Access-Control-Allow-Origin', '*')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
        response.headers.add('Access-Control-Allow-Methods', 'GET,POST,PUT,DELETE,OPTIONS')
        return response

    prefix = SERVICE_PREFIXES.get(service, "")

    # Avoid prefix duplication if path already starts with prefix
    if path.startswith(prefix):
        url = f"{SERVICES[service]}/{path}"
    elif path:
        url = f"{SERVICES[service]}/{prefix}/{path}"
    else:
        url = f"{SERVICES[service]}/{prefix}"

    headers = {k: v for k, v in request.headers if k.lower() != "host"}

    resp = requests.request(
        method=request.method,
        url=url,
        headers=headers,
        json=request.get_json(silent=True),
        params=request.args,
        timeout=10
    )

    excluded_headers = ['content-encoding', 'content-length', 'transfer-encoding', 'connection']
    headers = [(name, value) for (name, value) in resp.raw.headers.items() if name.lower() not in excluded_headers]

    return (resp.content, resp.status_code, headers)

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=8080, debug=True)
