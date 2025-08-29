from flask import Flask, request, jsonify, make_response
from flask_cors import CORS
import sqlite3, jwt, datetime, hashlib, os

app = Flask(__name__)
CORS(app, resources={r"/auth/*": {"origins": ["http://localhost:4200", "http://127.0.0.1:4200"]}})

SECRET_KEY = os.getenv("SECRET_KEY", "mysecret")
DB_PATH = os.getenv("DB_PATH", "auth.db")

def get_db():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn

conn = get_db()
conn.execute("""
    CREATE TABLE IF NOT EXISTS users (
        id INTEGER PRIMARY KEY,
        name TEXT,
        email TEXT UNIQUE,
        password TEXT,
        role TEXT
    )
""")
conn.commit()
conn.close()

@app.route("/auth/register", methods=["POST", "OPTIONS"])
def register():
    if request.method == "OPTIONS":
        response = make_response()
        response.status_code = 200
        response.headers.add('Access-Control-Allow-Origin', 'http://localhost:4200')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
        response.headers.add('Access-Control-Allow-Methods', 'POST,OPTIONS')
        return response
    
    try:
        data = request.json or {}
        if not all(k in data for k in ("name", "email", "password", "role")):
            return jsonify({"error": "Missing required fields"}), 400

        hashed = hashlib.sha256(data["password"].encode()).hexdigest()
        conn = get_db()
        cur = conn.cursor()
        cur.execute(
            "INSERT INTO users (name, email, password, role) VALUES (?, ?, ?, ?)",
            (data["name"], data["email"], hashed, data["role"])
        )
        conn.commit()
        cur = conn.execute("SELECT id, name, email, role FROM users WHERE email=?", (data["email"],))
        user = dict(cur.fetchone())
        return jsonify(user), 201
    except sqlite3.IntegrityError:
        return jsonify({"error": "Email already exists"}), 409
    except Exception:
        return jsonify({"error": "Internal server error"}), 500

@app.route("/auth/login", methods=["POST", "OPTIONS"])
def login():
    if request.method == "OPTIONS":
        response = make_response()
        response.status_code = 200
        response.headers.add('Access-Control-Allow-Origin', 'http://localhost:4200')
        response.headers.add('Access-Control-Allow-Headers', 'Content-Type,Authorization')
        response.headers.add('Access-Control-Allow-Methods', 'POST,OPTIONS')
        return response

    data = request.json or {}
    if not all(k in data for k in ("email", "password")):
        return jsonify({"error": "Missing credentials"}), 400

    conn = get_db()
    cur = conn.execute("SELECT * FROM users WHERE email = ?", (data["email"],))
    user = cur.fetchone()
    if not user:
        return jsonify({"error": "User not found"}), 404

    hashed = hashlib.sha256(data["password"].encode()).hexdigest()
    if hashed != user["password"]:
        return jsonify({"error": "Invalid credentials"}), 401

    token = jwt.encode(
        {"id": user["id"], "role": user["role"], "name": user["name"], "exp": datetime.datetime.utcnow() + datetime.timedelta(hours=2)},
        SECRET_KEY,
        algorithm="HS256"
    )
    return jsonify({"token": token})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)
