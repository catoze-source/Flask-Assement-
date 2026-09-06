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
def dashboard():
    return render_template("dashboard.html")


@app.route("/tasks")
def tasks_page():
    task_filter = request.args.get("filter", "all")
    priority_filter = request.args.get("priority", "all")
    search = request.args.get("search", "")
    sort = request.args.get("sort", "none")

    conn = get_db_connection()

    query = "SELECT * FROM tasks WHERE 1=1"
    params = []

    if task_filter == "completed":
        query += " AND completed = 1"
    elif task_filter == "active":
        query += " AND completed = 0"

    if priority_filter != "all":
        query += " AND priority = ?"
        params.append(priority_filter)

    if search:
        query += " AND (title LIKE ? OR subject LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])

    if sort == "oldest":
        query += " ORDER BY due_date ASC"
    elif sort == "newest":
        query += " ORDER BY due_date DESC"

    tasks = conn.execute(query, params).fetchall()
    conn.close()

    return render_template(
        "tasks.html",
        tasks=tasks,
        task_filter=task_filter,
        priority_filter=priority_filter,
        search=search,
        sort=sort,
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

    return redirect("/tasks")


@app.route("/complete/<int:task_id>", methods=["POST"])
def complete_task(task_id):
    conn = get_db_connection()
    conn.execute("UPDATE tasks SET completed = 1 WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()

    return redirect("/tasks")


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    conn = get_db_connection()
    conn.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
    conn.commit()
    conn.close()

    return redirect("/tasks")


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

    return redirect("/tasks")


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000, debug=True)
