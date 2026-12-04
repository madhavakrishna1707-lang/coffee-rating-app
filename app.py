from flask import Flask, jsonify, render_template
import sqlite3

app = Flask(__name__)
DATABASE = "coffee.db"


def connect_db():
    connection = sqlite3.connect(DATABASE)
    connection.row_factory = sqlite3.Row
    return connection


def init_db():
    with connect_db() as connection:
        connection.execute("""
            CREATE TABLE IF NOT EXISTS coffees (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                votes INTEGER NOT NULL DEFAULT 0
            )
        """)

        count = connection.execute(
            "SELECT COUNT(*) FROM coffees"
        ).fetchone()[0]

        if count == 0:
            connection.executemany(
                "INSERT INTO coffees (name) VALUES (?)",
                [("Espresso",), ("Latte",), ("Cappuccino",)]
            )


@app.route("/")
def home():
    return render_template("index.html")


@app.route("/api/coffees", methods=["GET"])
def get_coffees():
    with connect_db() as connection:
        coffees = connection.execute(
            "SELECT id, name, votes FROM coffees ORDER BY id"
        ).fetchall()
        return jsonify([dict(coffee) for coffee in coffees])


@app.route("/api/coffees/<int:coffee_id>/vote", methods=["POST"])
def vote_for_coffee(coffee_id):
    with connect_db() as connection:
        result = connection.execute(
            "UPDATE coffees SET votes = votes + 1 WHERE id = ?",
            (coffee_id,)
        )

        if result.rowcount == 0:
            return jsonify({"error": "Coffee item not found."}), 404

        coffee = connection.execute(
            "SELECT id, name, votes FROM coffees WHERE id = ?",
            (coffee_id,)
        ).fetchone()

        return jsonify(dict(coffee))


if __name__ == "__main__":
    init_db()
    app.run(debug=True)