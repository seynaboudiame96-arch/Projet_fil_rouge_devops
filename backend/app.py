import os
import time
import pymysql
from flask import Flask, request, jsonify
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash

app = Flask(__name__)
CORS(app)

DB_HOST = os.getenv("DB_HOST", "db")
DB_PORT = int(os.getenv("DB_PORT", "3306"))
DB_NAME = os.getenv("DB_NAME", "app_db")
DB_USER = os.getenv("DB_USER", "app_user")
DB_PASSWORD = os.getenv("DB_PASSWORD", "")


def get_connection():
    return pymysql.connect(
        host=DB_HOST,
        port=DB_PORT,
        user=DB_USER,
        password=DB_PASSWORD,
        database=DB_NAME,
        cursorclass=pymysql.cursors.DictCursor,
        autocommit=True,
    )


def init_db(retries=15, delay=2):
    last_error = None
    for attempt in range(1, retries + 1):
        try:
            conn = get_connection()
            with conn.cursor() as cur:
                cur.execute(
                    """
                    CREATE TABLE IF NOT EXISTS users (
                        id INT AUTO_INCREMENT PRIMARY KEY,
                        username VARCHAR(80) NOT NULL,
                        email VARCHAR(120) NOT NULL UNIQUE,
                        password_hash VARCHAR(255) NOT NULL,
                        bio VARCHAR(255) DEFAULT '',
                        created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
                    )
                    """
                )
            conn.close()
            return
        except Exception as exc:
            last_error = exc
            print(f"[init_db] Tentative {attempt}/{retries} échouée : {exc}", flush=True)
            time.sleep(delay)
    raise RuntimeError(f"Impossible de se connecter à MySQL après {retries} tentatives : {last_error}") from last_error

@app.get("/health")
def health():
    return jsonify({"status": "ok"}), 200


@app.post("/api/register")
def register():
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""
    bio = (data.get("bio") or "").strip()

    if not username or not email or not password:
        return jsonify({"error": "Nom d'utilisateur, email et mot de passe requis."}), 400

    password_hash = generate_password_hash(password)
    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(
                "INSERT INTO users (username, email, password_hash, bio) VALUES (%s, %s, %s, %s)",
                (username, email, password_hash, bio),
            )
            user_id = cur.lastrowid
        conn.close()
        return jsonify({"id": user_id, "username": username, "email": email, "bio": bio}), 201
    except pymysql.err.IntegrityError:
        return jsonify({"error": "Cet email est déjà utilisé."}), 409
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.post("/api/login")
def login():
    data = request.get_json(silent=True) or {}
    email = (data.get("email") or "").strip().lower()
    password = data.get("password") or ""

    if not email or not password:
        return jsonify({"error": "Email et mot de passe requis."}), 400

    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(
                "SELECT id, username, email, password_hash, bio FROM users WHERE email = %s",
                (email,),
            )
            user = cur.fetchone()
        conn.close()

        if not user or not check_password_hash(user["password_hash"], password):
            return jsonify({"error": "Identifiants invalides."}), 401

        return jsonify(
            {
                "id": user["id"],
                "username": user["username"],
                "email": user["email"],
                "bio": user["bio"],
            }
        ), 200
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


@app.put("/api/profile/<int:user_id>")
def update_profile(user_id):
    data = request.get_json(silent=True) or {}
    username = (data.get("username") or "").strip()
    bio = (data.get("bio") or "").strip()

    if not username:
        return jsonify({"error": "Le nom d'utilisateur est requis."}), 400

    try:
        conn = get_connection()
        with conn.cursor() as cur:
            cur.execute(
                "UPDATE users SET username = %s, bio = %s WHERE id = %s",
                (username, bio, user_id),
            )
            if cur.rowcount == 0:
                conn.close()
                return jsonify({"error": "Utilisateur introuvable."}), 404
            cur.execute(
                "SELECT id, username, email, bio FROM users WHERE id = %s",
                (user_id,),
            )
            updated = cur.fetchone()
        conn.close()
        return jsonify(updated), 200
    except Exception as exc:
        return jsonify({"error": str(exc)}), 500


if __name__ == "__main__":
    init_db()
    app.run(host="0.0.0.0", port=5000)