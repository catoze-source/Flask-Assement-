"""
This runs my Study Planner website using Flask and SQLite.
Manages study tasks using an SQLite database, including adding, editing,
deleting, completing, filtering and displaying tasks.
"""

import os
import sqlite3
from flask import Flask, render_template, request, redirect

# Creates the Flask application
app = Flask(__name__)

# Creates a reliable path to the database file
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DATABASE = os.path.join(BASE_DIR, "flask_assement.db")


def get_db_connection():
    """Creates and returns a connection to the SQLite database."""
    conn = sqlite3.connect(DATABASE)
    conn.row_factory = sqlite3.Row
    return conn


@app.route("/")
def dashboard():
    """Loads the dashboard with task statistics and upcoming tasks."""
    conn = get_db_connection()

    # Counts tasks for each dashboard category
    total_tasks = conn.execute("SELECT COUNT(*) FROM tasks").fetchone()[0]
    active_tasks = conn.execute(
        "SELECT COUNT(*) FROM tasks WHERE completed = 0"
    ).fetchone()[0]
    completed_tasks = conn.execute(
        "SELECT COUNT(*) FROM tasks WHERE completed = 1"
    ).fetchone()[0]
    high_priority_tasks = conn.execute(
        "SELECT COUNT(*) FROM tasks WHERE priority = 'High' AND completed = 0"
    ).fetchone()[0]

    # Gets the next four active tasks with due dates
    upcoming_tasks = conn.execute(
        "SELECT * FROM tasks WHERE completed = 0 AND due_date != '' "
        "ORDER BY due_date ASC LIMIT 4"
    ).fetchall()

    # Gets the closest active task for the focus section
    focus_task = conn.execute(
        "SELECT * FROM tasks WHERE completed = 0 "
        "ORDER BY due_date ASC LIMIT 1"
    ).fetchone()

    conn.close()

    # Sends the dashboard data to the HTML template
    return render_template(
        "dashboard.html",
        total_tasks=total_tasks,
        active_tasks=active_tasks,
        completed_tasks=completed_tasks,
        high_priority_tasks=high_priority_tasks,
        upcoming_tasks=upcoming_tasks,
        focus_task=focus_task,
    )


@app.route("/tasks")
def tasks_page():
    """Displays tasks and allows them to be filtered, searched and sorted."""

    # Gets the options selected by the user
    task_filter = request.args.get("filter", "all")
    priority_filter = request.args.get("priority", "all")
    search = request.args.get("search", "")
    sort = request.args.get("sort", "none")

    conn = get_db_connection()

    # Starts a query that can have filters added to it
    query = "SELECT * FROM tasks WHERE 1=1"
    params = []

    # Filters tasks by their completion status
    if task_filter == "completed":
        query += " AND completed = 1"
    elif task_filter == "active":
        query += " AND completed = 0"

    # Filters tasks by priority
    if priority_filter != "all":
        query += " AND priority = ?"
        params.append(priority_filter)

    # Searches for the entered text in the title or subject
    if search:
        query += " AND (title LIKE ? OR subject LIKE ?)"
        params.extend([f"%{search}%", f"%{search}%"])

    # Sorts tasks by their due date
    if sort == "oldest":
        query += " ORDER BY due_date ASC"
    elif sort == "newest":
        query += " ORDER BY due_date DESC"

    # Runs the finished query and gets the matching tasks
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
    """Adds a new task to the database using information from the form."""

    # Gets the task information entered by the user
    title = request.form["title"]
    subject = request.form["subject"]
    due_date = request.form["due_date"]
    priority = request.form["priority"]

    # Inserts the new task into the database
    conn = get_db_connection()
    conn.execute(
        "INSERT INTO tasks "
        "(title, subject, due_date, completed, priority) "
        "VALUES (?, ?, ?, ?, ?)",
        (title, subject, due_date, 0, priority),
    )
    conn.commit()
    conn.close()

    return redirect("/tasks")


@app.route("/complete/<int:task_id>", methods=["POST"])
def complete_task(task_id):
    """Marks the selected task as completed."""

    # Changes the selected task's completed value to 1
    conn = get_db_connection()
    conn.execute(
        "UPDATE tasks SET completed = 1 WHERE id = ?",
        (task_id,),
    )
    conn.commit()
    conn.close()

    return redirect("/tasks")


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete_task(task_id):
    """Deletes the selected task from the database."""

    # Removes the task that matches the selected ID
    conn = get_db_connection()
    conn.execute(
        "DELETE FROM tasks WHERE id = ?",
        (task_id,),
    )
    conn.commit()
    conn.close()

    return redirect("/tasks")


@app.route("/edit/<int:task_id>")
def edit_task(task_id):
    """Loads the selected task so its information can be edited."""

    # Finds the selected task using its ID
    conn = get_db_connection()
    task = conn.execute(
        "SELECT * FROM tasks WHERE id = ?",
        (task_id,),
    ).fetchone()
    conn.close()

    return render_template("edit.html", task=task)


@app.route("/calendar")
def calendar():
    """Displays active tasks in due date order on the calendar page."""

    # Gets all active tasks and orders them by due date
    conn = get_db_connection()
    tasks = conn.execute(
        "SELECT * FROM tasks WHERE completed = 0 "
        "ORDER BY due_date ASC"
    ).fetchall()
    conn.close()

    return render_template("calendar.html", tasks=tasks)


@app.route("/update/<int:task_id>", methods=["POST"])
def update_task(task_id):
    """Updates the selected task with the edited information."""

    # Gets the updated information from the edit form
    title = request.form["title"]
    subject = request.form["subject"]
    due_date = request.form["due_date"]
    priority = request.form["priority"]

    # Updates the matching task in the database
    conn = get_db_connection()
    conn.execute(
        "UPDATE tasks SET title = ?, subject = ?, due_date = ?, "
        "priority = ? WHERE id = ?",
        (title, subject, due_date, priority, task_id),
    )
    conn.commit()
    conn.close()

    return redirect("/tasks")


# Starts the Flask website on port 5001
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5001, debug=True)