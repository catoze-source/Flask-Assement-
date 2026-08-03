
import os
import sqlite3
from flask import Flask, render_template, request, redirect

app = Flask(__name__)

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "flask_assement.db")


def get_db_connection():
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def index():
    task_filter = request.args.get("filter", "all")
    search = request.args.get("search", "")

    conn = get_db_connection()

    query = "SELECT * FROM tasks WHERE 1=1"
    params = []

    if task_filter == "completed":
        query += " AND completed = 1"
    elif task_filter == "active":
        query += " AND completed = 0"

    if search:
        query += " AND (title LIKE ? OR subject LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])

    tasks = conn.execute(query, params).fetchall()
    conn.close()

    return render_template(
        "index.html",
        tasks=tasks,
        task_filter=task_filter,
        search=search
    )


@app.route("/add", methods=["POST"])
def add_task():
    title = request.form["title"]
    subject = request.form["subject"]
    due_date = request.form["due_date"]
    priority = request.form["priority"]

    conn = get_db_connection()
    conn.execute(
        "INSERT INTO tasks (title, subject, due_date, completed, priority) VALUES (?, ?, ?, ?, ?)",
        (title, subject, due_date, 0, priority),
    )
    conn.commit()
    conn.close()

    return redirect("/")


@app.route("/complete/<int:task_id>", methods=["POST"])
def complete_task(task_id):
    conn = get_db_connection()
    conn.execute("UPDATE tasks SET completed = 1 WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()

    return redirect("/")


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()

    return redirect("/")

@app.route("/edit/<int:task_id>")
def edit_task(task_id):
    conn = get_db_connection()
    task = conn.execute("SELECT * FROM tasks WHERE id = ?", (task_id,)).fetchone()
    conn.close()

    return render_template("edit.html", task=task)


@app.route("/update/<int:task_id>", methods=["POST"])
def update_task(task_id):
    title = request.form["title"]
    subject = request.form["subject"]
    due_date = request.form["due_date"]
    priority = request.form["priority"]

    conn = get_db_connection()
    conn.execute(
        "UPDATE tasks SET title = ?, subject = ?, due_date = ?, priority = ? WHERE id = ?",
        (title, subject, due_date, priority, task_id),
    )
    conn.commit()
    conn.close()

    return redirect("/")


if __name__ == "__main__":
    app.run(debug=True)
