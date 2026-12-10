import csv
import io
import sqlite3
from functools import wraps

from flask import (Flask, Response, g, jsonify, redirect, render_template,
                   request, session)
from werkzeug.security import check_password_hash, generate_password_hash

app = Flask(__name__)
app.secret_key = "change-this-secret-key"  # production ma badlo
DB = "expenses.db"


# ---------- Database ----------
def get_db():
    if "db" not in g:
        g.db = sqlite3.connect(DB)
        g.db.row_factory = sqlite3.Row
    return g.db


@app.teardown_appcontext
def close_db(_=None):
    db = g.pop("db", None)
    if db:
        db.close()


def init_db():
    db = sqlite3.connect(DB)
    db.executescript(
        """
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE NOT NULL,
            password_hash TEXT NOT NULL
        );
        CREATE TABLE IF NOT EXISTS expenses (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER NOT NULL,
            title TEXT NOT NULL,
            amount REAL NOT NULL,
            category TEXT NOT NULL,
            date TEXT NOT NULL,
            FOREIGN KEY (user_id) REFERENCES users (id)
        );
        """
    )
    db.commit()
    db.close()


# ---------- Auth helpers ----------
def login_required(f):
    @wraps(f)
    def wrapper(*args, **kwargs):
        if "user_id" not in session:
            if request.path.startswith("/api/"):
                return jsonify(error="Login required"), 401
            return redirect("/login")
        return f(*args, **kwargs)

    return wrapper


# ---------- Pages ----------
@app.route("/")
@login_required
def index():
    return render_template("index.html", username=session["username"])


@app.route("/login")
def login_page():
    return render_template("login.html")


# ---------- Auth API ----------
@app.post("/api/register")
def register():
    data = request.get_json() or {}
    username = data.get("username", "").strip()
    password = data.get("password", "")
    if len(username) < 3 or len(password) < 6:
        return jsonify(error="Username 3+ ane password 6+ characters hovo joiye"), 400
    try:
        db = get_db()
        db.execute(
            "INSERT INTO users (username, password_hash) VALUES (?, ?)",
            (username, generate_password_hash(password)),
        )
        db.commit()
    except sqlite3.IntegrityError:
        return jsonify(error="Aa username pehla thi che"), 409
    return jsonify(message="Registered"), 201


@app.post("/api/login")
def login():
    data = request.get_json() or {}
    user = get_db().execute(
        "SELECT * FROM users WHERE username = ?", (data.get("username", ""),)
    ).fetchone()
    if not user or not check_password_hash(user["password_hash"], data.get("password", "")):
        return jsonify(error="Khotu username ke password"), 401
    session["user_id"] = user["id"]
    session["username"] = user["username"]
    return jsonify(message="Logged in")


@app.post("/api/logout")
def logout():
    session.clear()
    return jsonify(message="Logged out")


# ---------- Expenses API ----------
@app.get("/api/expenses")
@login_required
def list_expenses():
    rows = get_db().execute(
        "SELECT * FROM expenses WHERE user_id = ? ORDER BY date DESC, id DESC",
        (session["user_id"],),
    ).fetchall()
    return jsonify([dict(r) for r in rows])


@app.post("/api/expenses")
@login_required
def add_expense():
    d = request.get_json() or {}
    try:
        amount = float(d.get("amount"))
    except (TypeError, ValueError):
        return jsonify(error="Amount number hovo joiye"), 400
    if not d.get("title") or not d.get("date") or amount <= 0:
        return jsonify(error="Badhi details barabar bharo"), 400
    db = get_db()
    cur = db.execute(
        "INSERT INTO expenses (user_id, title, amount, category, date) VALUES (?,?,?,?,?)",
        (session["user_id"], d["title"].strip(), amount, d.get("category", "Other"), d["date"]),
    )
    db.commit()
    return jsonify(id=cur.lastrowid), 201


@app.delete("/api/expenses/<int:expense_id>")
@login_required
def delete_expense(expense_id):
    db = get_db()
    db.execute(
        "DELETE FROM expenses WHERE id = ? AND user_id = ?",
        (expense_id, session["user_id"]),
    )
    db.commit()
    return jsonify(message="Deleted")


@app.get("/api/summary")
@login_required
def summary():
    db = get_db()
    uid = session["user_id"]
    total = db.execute(
        "SELECT COALESCE(SUM(amount),0) FROM expenses WHERE user_id=?", (uid,)
    ).fetchone()[0]
    month = db.execute(
        "SELECT COALESCE(SUM(amount),0) FROM expenses WHERE user_id=? AND strftime('%Y-%m',date)=strftime('%Y-%m','now')",
        (uid,),
    ).fetchone()[0]
    cats = db.execute(
        "SELECT category, SUM(amount) AS total FROM expenses WHERE user_id=? GROUP BY category",
        (uid,),
    ).fetchall()
    return jsonify(total=total, this_month=month, by_category=[dict(c) for c in cats])


@app.get("/api/export")
@login_required
def export_csv():
    rows = get_db().execute(
        "SELECT date, title, category, amount FROM expenses WHERE user_id=? ORDER BY date",
        (session["user_id"],),
    ).fetchall()
    out = io.StringIO()
    w = csv.writer(out)
    w.writerow(["Date", "Title", "Category", "Amount"])
    for r in rows:
        w.writerow(list(r))
    return Response(
        out.getvalue(),
        mimetype="text/csv",
        headers={"Content-Disposition": "attachment; filename=expenses.csv"},
    )


if __name__ == "__main__":
    init_db()
    app.run(debug=True)
