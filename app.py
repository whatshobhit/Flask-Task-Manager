import sqlite3
from contextlib import closing

from flask import Flask, redirect, render_template, request, url_for

app = Flask(__name__)
DATABASE = "tasks.db"


def run_query(sql, params=()):
    """Run one SQL statement and return any rows."""
    with closing(sqlite3.connect(DATABASE)) as conn:
        conn.row_factory = sqlite3.Row
        with conn:  # saves (commits) the change
            return conn.execute(sql, params).fetchall()


def init_db():
    run_query(
        """CREATE TABLE IF NOT EXISTS tasks (
               id INTEGER PRIMARY KEY AUTOINCREMENT,
               title TEXT NOT NULL,
               done INTEGER NOT NULL DEFAULT 0
           )"""
    )


@app.route("/")
def index():
    tasks = run_query("SELECT * FROM tasks ORDER BY done, id DESC")
    return render_template("index.html", tasks=tasks)


@app.route("/add", methods=["POST"])
def add():
    title = request.form.get("title", "").strip()
    if title:
        run_query("INSERT INTO tasks (title) VALUES (?)", (title,))
    return redirect(url_for("index"))


@app.route("/toggle/<int:task_id>", methods=["POST"])
def toggle(task_id):
    run_query("UPDATE tasks SET done = 1 - done WHERE id = ?", (task_id,))
    return redirect(url_for("index"))


@app.route("/delete/<int:task_id>", methods=["POST"])
def delete(task_id):
    run_query("DELETE FROM tasks WHERE id = ?", (task_id,))
    return redirect(url_for("index"))


init_db()

if __name__ == "__main__":
    app.run()
