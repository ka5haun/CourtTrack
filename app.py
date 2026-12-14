from flask import Flask, redirect, render_template, request, url_for
from database import get_db_connection, init_db

app = Flask(__name__)

init_db()


@app.route("/")
def index():
    return render_template("index.html", form_data={})


@app.route("/players", methods=["POST"])
def add_player():
    name = request.form.get("name", "").strip()
    jersey_number_input = request.form.get("jersey_number", "").strip()
    position = request.form.get("position", "").strip()

    if not jersey_number_input.isdecimal():
        return (
            render_template(
                "index.html",
                error="Jersey number must be a non-negative whole number.",
                form_data=request.form,
            ),
            400,
        )
    jersey_number = int(jersey_number_input)

    if not name or not position:
        return (
            render_template(
                "index.html",
                error="Name and position are required.",
                form_data=request.form,
            ),
            400,
        )

    connection = get_db_connection()
    try:
        connection.execute(
            """
            INSERT INTO players (name, jersey_number, position)
            VALUES (?, ?, ?)
            """,
            (name, jersey_number, position),
        )
        connection.commit()
    finally:
        connection.close()

    return redirect(url_for("index"))


if __name__ == "__main__":
    app.run(debug=True)