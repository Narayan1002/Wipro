from flask import Flask, request, jsonify, make_response
from flask_cors import CORS
import sqlite3, jwt, os

app = Flask(__name__)
CORS(app, resources={r"/expenses*": {"origins": ["http://localhost:4200", "http://127.0.0.1:4200"]}})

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

def authenticate_request():
    auth_header = request.headers.get("Authorization")
    if not auth_header:
        return None
    try:
        token = auth_header.split()[1]
        return jwt.decode(token, SECRET_KEY, algorithms=["HS256"])
    except Exception:
        return None

@app.route("/expenses", methods=["POST", "OPTIONS"])
def add_expense():
    if request.method == "OPTIONS":
        response = make_response()
        response.status_code = 200
        response.headers.add('Access-Control-Allow-Origin', 'http://localhost:4200')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
        response.headers.add('Access-Control-Allow-Methods', 'POST,OPTIONS')
        return response

    user = authenticate_request()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.json or {}
    amount = data.get("amount")
    description = data.get("description")
    if not amount or not description:
        return jsonify({"error": "Missing fields"}), 400

    try:
        conn = get_db()
        conn.execute(
            "INSERT INTO expenses (employee_id, employee_name, amount, description, status, remarks) VALUES (?, ?, ?, ?, ?, ?)",
            (user["id"], user.get("name", ""), amount, description, "Pending", None)
        )
        conn.commit()
        return jsonify({"message": "Expense added"}), 201
    except Exception:
        return jsonify({"error": "Internal server error"}), 500

@app.route("/expenses", methods=["GET", "OPTIONS"])
def get_expenses():
    if request.method == "OPTIONS":
        response = make_response()
        response.status_code = 200
        response.headers.add('Access-Control-Allow-Origin', 'http://localhost:4200')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
        response.headers.add('Access-Control-Allow-Methods', 'GET,OPTIONS')
        return response

    user = authenticate_request()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    conn = get_db()
    cur = conn.execute("SELECT * FROM expenses WHERE employee_id = ?", (user["id"],))
    return jsonify([dict(row) for row in cur.fetchall()])

@app.route("/expenses/<int:eid>", methods=["PUT", "OPTIONS"])
def edit_expense(eid):
    if request.method == "OPTIONS":
        response = make_response()
        response.status_code = 200
        response.headers.add('Access-Control-Allow-Origin', 'http://localhost:4200')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
        response.headers.add('Access-Control-Allow-Methods', 'PUT,OPTIONS')
        return response

    user = authenticate_request()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    data = request.json or {}
    conn = get_db()
    cur = conn.execute("SELECT * FROM expenses WHERE id=? AND employee_id=?", (eid, user["id"]))
    exp = cur.fetchone()
    if not exp:
        return jsonify({"error": "Not found"}), 404
    if exp["status"] != "Pending":
        return jsonify({"error": "Cannot edit non-pending expense"}), 403

    conn.execute("UPDATE expenses SET amount=?, description=? WHERE id=?",
                 (data.get("amount", exp["amount"]), data.get("description", exp["description"]), eid))
    conn.commit()
    return jsonify({"message": "Expense updated"}), 200

@app.route("/expenses/<int:eid>", methods=["DELETE", "OPTIONS"])
def delete_expense(eid):
    if request.method == "OPTIONS":
        response = make_response()
        response.status_code = 200
        response.headers.add('Access-Control-Allow-Origin', 'http://localhost:4200')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
        response.headers.add('Access-Control-Allow-Methods', 'DELETE,OPTIONS')
        return response

    user = authenticate_request()
    if not user:
        return jsonify({"error": "Unauthorized"}), 401

    conn = get_db()
    cur = conn.execute("SELECT * FROM expenses WHERE id=? AND employee_id=?", (eid, user["id"]))
    exp = cur.fetchone()
    if not exp:
        return jsonify({"error": "Not found"}), 404
    if exp["status"] != "Pending":
        return jsonify({"error": "Cannot delete non-pending expense"}), 403

    conn.execute("DELETE FROM expenses WHERE id=?", (eid,))
    conn.commit()
    return jsonify({"message": "Expense deleted"}), 200

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5002, debug=True)
