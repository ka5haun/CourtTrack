from datetime import date
from datetime import datetime

from flask import Flask, redirect, render_template, request, url_for
from database import init_db, get_db_connection

app = Flask(__name__)

init_db()


@app.route("/")
def index():
    conn = get_db_connection()

    players = conn.execute(
        "SELECT * FROM players ORDER BY name"
    ).fetchall()

    games = conn.execute("""
        SELECT game_stats.*, players.name AS player_name
        FROM game_stats
        JOIN players ON game_stats.player_id = players.id
        ORDER BY game_date DESC, game_stats.id DESC
    """).fetchall()

    conn.close()

    return render_template(
        "index.html",
        players=players,
        games=games
    )


def render_home_with_error(error, game_form_data):
    conn = get_db_connection()
    try:
        players = conn.execute(
            "SELECT * FROM players ORDER BY name"
        ).fetchall()
    finally:
        conn.close()

    return render_template(
        "index.html",
        players=players,
        error=error,
        game_form_data=game_form_data,
    ), 400


@app.route("/add_player", methods=["POST"])
def add_player():
    name = request.form.get("name", "").strip()
    jersey_number = request.form.get("jersey_number", "")
    position = request.form.get("position", "")

    valid_positions = ["PG", "SG", "SF", "PF", "C"]

    if not name or position not in valid_positions:
        return "Invalid player information.", 400

    try:
        jersey_number = int(jersey_number)

        if not 0 <= jersey_number <= 99:
            return "Jersey number must be between 0 and 99.", 400

    except ValueError:
        return "Invalid jersey number.", 400

    conn = get_db_connection()

    conn.execute(
        """
        INSERT INTO players (name, jersey_number, position)
        VALUES (?, ?, ?)
        """,
        (name, jersey_number, position)
    )

    conn.commit()
    conn.close()

    return redirect(url_for("index"))


@app.route("/game_stats", methods=["POST"])
def record_game_stats():
    player_id_input = request.form.get("player_id", "").strip()
    game_date = request.form.get("game_date", "").strip()
    stat_names = ("points", "rebounds", "assists", "steals", "blocks")
    game_form_data = request.form

    if not player_id_input.isdecimal():
        return render_home_with_error("Select a valid player.", game_form_data)

    try:
        player_id = int(player_id_input)
        parsed_date = datetime.strptime(game_date, "%Y-%m-%d")
        if parsed_date.date().isoformat() != game_date:
            raise ValueError
    except ValueError:
        return render_home_with_error(
            "Enter a valid game date and player.", game_form_data
        )

    stats = []
    try:
        for stat_name in stat_names:
            stat_value = request.form.get(stat_name, "").strip()
            if not stat_value.isdecimal():
                raise ValueError
            stats.append(int(stat_value))
    except ValueError:
        return render_home_with_error(
            "Statistics must be non-negative whole numbers.", game_form_data
        )

    conn = get_db_connection()
    try:
        player = conn.execute(
            "SELECT id FROM players WHERE id = ?",
            (player_id,),
        ).fetchone()
        if player is None:
            return render_home_with_error("Select an existing player.", game_form_data)

        conn.execute(
            """
            INSERT INTO game_stats (
                player_id, game_date, points, rebounds, assists, steals, blocks
            )
            VALUES (?, ?, ?, ?, ?, ?, ?)
            """,
            (player_id, game_date, *stats),
        )
        conn.commit()
    finally:
        conn.close()

    return redirect(url_for("index"))

@app.route("/add_game", methods=["POST"])
def add_game():
    try:
        player_id = int(request.form.get("player_id", ""))
        game_date = request.form.get("game_date", "")

        date.fromisoformat(game_date)

        points = int(request.form.get("points", ""))
        rebounds = int(request.form.get("rebounds", ""))
        assists = int(request.form.get("assists", ""))
        steals = int(request.form.get("steals", ""))
        blocks = int(request.form.get("blocks", ""))

        stats = [points, rebounds, assists, steals, blocks]

        if any(stat < 0 for stat in stats):
            return "Statistics cannot be negative.", 400

    except ValueError:
        return "Invalid game statistics.", 400

    conn = get_db_connection()

    player = conn.execute(
        "SELECT id FROM players WHERE id = ?",
        (player_id,)
    ).fetchone()

    if player is None:
        conn.close()
        return "Player not found.", 400

    conn.execute("""
        INSERT INTO game_stats (
            player_id, game_date, points,
            rebounds, assists, steals, blocks
        )
        VALUES (?, ?, ?, ?, ?, ?, ?)
    """, (
        player_id, game_date, points,
        rebounds, assists, steals, blocks
    ))

    conn.commit()
    conn.close()

    return redirect(url_for("index"))

if __name__ == "__main__":
    app.run(debug=True)
