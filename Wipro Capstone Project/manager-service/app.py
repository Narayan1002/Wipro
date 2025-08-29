from flask import Flask, request, jsonify, make_response
from flask_cors import CORS
import sqlite3, jwt, os

app = Flask(__name__)
CORS(app, resources={r"/manager/*": {"origins": ["http://localhost:4200", "http://127.0.0.1:4200"]}})

SECRET_KEY = os.getenv("SECRET_KEY", "mysecret")
DB_PATH = os.getenv("DB_PATH", "expense.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

conn = get_db()
conn.execute("""
    CREATE TABLE IF NOT EXISTS expenses (
        id INTEGER PRIMARY KEY,
        employee_id INTEGER,
        employee_name TEXT,
        amount REAL,
        description TEXT,
        status TEXT,
        remarks TEXT
    )
""")
conn.commit()
conn.close()

def authenticate_manager():
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        return None
    try:
        token = auth_header.split()[1]
        payload = jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
        return payload if payload.get("role") == "MANAGER" else None
    except Exception:
        return None

@app.route("/manager/expenses", methods=["GET", "OPTIONS"])
def get_team_expenses():
    if request.method == "OPTIONS":
        response = make_response()
        response.status_code = 200
        response.headers.add('Access-Control-Allow-Origin', 'http://localhost:4200')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
        response.headers.add('Access-Control-Allow-Methods', 'GET,OPTIONS')
        return response

    user = authenticate_manager()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    conn = get_db()
    cur = conn.execute("SELECT * FROM expenses")
    return jsonify([dict(row) for row in cur.fetchall()])

@app.route("/manager/expenses/<int:eid>/status", methods=["PUT", "OPTIONS"])
def update_status(eid):
    if request.method == "OPTIONS":
        response = make_response()
        response.status_code = 200
        response.headers.add('Access-Control-Allow-Origin', 'http://localhost:4200')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
        response.headers.add('Access-Control-Allow-Methods', 'PUT,OPTIONS')
        return response

    user = authenticate_manager()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.json or {}
    new_status = data.get("status")
    if new_status not in ("Approved", "Rejected"):
        return jsonify({"error": "Invalid status"}), 400

    remarks = data.get("remarks", "")
    conn = get_db()
    cur = conn.execute("SELECT * FROM expenses WHERE id=?", (eid,))
    exp = cur.fetchone()
    if not exp:
        return jsonify({"error": "Not found"}), 404

    conn.execute("UPDATE expenses SET status=?, remarks=? WHERE id=?", (new_status, remarks, eid))
    conn.commit()
    return jsonify({"message": "Status updated"}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5003, debug=True)
