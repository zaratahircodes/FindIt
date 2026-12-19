from flask import Flask, render_template, request, redirect, url_for
import sqlite3
from datetime import datetime

app = Flask(__name__)

def get_db():
    conn = sqlite3.connect("findit.db")
    conn.row_factory = sqlite3.Row
    return conn

def create_table():
    conn = get_db()
    conn.execute("""
        CREATE TABLE IF NOT EXISTS items (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            item_name TEXT NOT NULL,
            category TEXT NOT NULL,
            description TEXT,
            location TEXT NOT NULL,
            contact TEXT NOT NULL,
            status TEXT NOT NULL,
            date TEXT
        )
    """)
    conn.commit()
    conn.close()

@app.route("/")
def home():
    conn = get_db()

    items = conn.execute(
        "SELECT * FROM items ORDER BY id DESC LIMIT 5"
    ).fetchall()

    total_items = conn.execute(
        "SELECT COUNT(*) FROM items"
    ).fetchone()[0]

    lost_items = conn.execute(
        "SELECT COUNT(*) FROM items WHERE status = 'Lost'"
    ).fetchone()[0]

    found_items = conn.execute(
        "SELECT COUNT(*) FROM items WHERE status = 'Found'"
    ).fetchone()[0]

    conn.close()

    return render_template(
        "index.html",
        items=items,
        total_items=total_items,
        lost_items=lost_items,
        found_items=found_items
    )

@app.route("/report", methods=["GET", "POST"])
def report():
    if request.method == "POST":
        conn = get_db()
        conn.execute("""
            INSERT INTO items
            (item_name, category, description, location,
             contact, status, date)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        """, (
            request.form["item_name"],
            request.form["category"],
            request.form["description"],
            request.form["location"],
            request.form["contact"],
            request.form["status"],
            datetime.now().strftime("%d-%m-%Y")
        ))
        conn.commit()
        conn.close()
        return redirect(url_for("items"))

    return render_template("report.html")

@app.route("/items")
def items():
    search = request.args.get("search", "")
    status = request.args.get("status", "")

    conn = get_db()
    query = "SELECT * FROM items WHERE item_name LIKE ?"
    params = ["%" + search + "%"]

    if status:
        query += " AND status = ?"
        params.append(status)

    query += " ORDER BY id DESC"
    items = conn.execute(query, params).fetchall()
    conn.close()

    return render_template(
        "items.html",
        items=items,
        search=search,
        selected_status=status
    )


@app.route("/delete/<int:item_id>", methods=["POST"])
def delete_item(item_id):
    conn = get_db()

    conn.execute(
        "DELETE FROM items WHERE id = ?",
        (item_id,)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("items"))


@app.route("/edit/<int:item_id>", methods=["GET", "POST"])
def edit_item(item_id):
    conn = get_db()

    item = conn.execute(
        "SELECT * FROM items WHERE id = ?", (item_id,)
    ).fetchone()

    if item is None:
        conn.close()
        return "Item not found", 404

    if request.method == "POST":
        conn.execute("""
            UPDATE items
            SET item_name = ?, category = ?, description = ?,
                location = ?, contact = ?, status = ?
            WHERE id = ?
        """, (
            request.form["item_name"],
            request.form["category"],
            request.form["description"],
            request.form["location"],
            request.form["contact"],
            request.form["status"],
            item_id
        ))

        conn.commit()
        conn.close()
        return redirect(url_for("items"))

    conn.close()
    return render_template("edit.html", item=item)

create_table()

if __name__ == "__main__":
    app.run()