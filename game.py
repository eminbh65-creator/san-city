
import os
from flask import Flask, send_from_directory, jsonify
from flask_socketio import SocketIO, emit
from flask import request

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get(
    "SECRET_KEY", "san-city-game-key"
)

socketio = SocketIO(
    app,
    cors_allowed_origins="*",
    async_mode="threading"
)

players = {}

@app.route("/")
def home():
    return send_from_directory(".", "index.html")

@app.route("/health")
def health():
    return jsonify({"status": "SAN CITY ONLINE"})

@socketio.on("join")
def join(data):
    sid = request.sid

    name = str(data.get("name", "Oyuncu"))[:16]

    players[sid] = {
        "x": 1500,
        "y": 1500,
        "a": 0,
        "vehicle": False,
        "name": name
    }

    # Her oyuncuya diğer oyuncuları gönder
    for player_id in list(players):
        others = {
            pid: player
            for pid, player in players.items()
            if pid != player_id
        }

        socketio.emit(
            "players",
            others,
            to=player_id
        )

    print(name, "şehre katıldı!")

@socketio.on("player_update")
def player_update(data):
    sid = request.sid

    if sid not in players:
        return

    try:
        x = float(data.get("x", 1500))
        y = float(data.get("y", 1500))
        a = float(data.get("a", 0))

        if not all(map(lambda v: abs(v) < 100000, [x, y, a])):
            return

        players[sid] = {
            "x": max(0, min(3000, x)),
            "y": max(0, min(3000, y)),
            "a": a,
            "vehicle": bool(data.get("vehicle", False)),
            "name": players[sid]["name"]
        }

        # Her oyuncuya diğerlerinin konumunu gönder
        for player_id in list(players):
            others = {
                pid: player
                for pid, player in players.items()
                if pid != player_id
            }

            socketio.emit(
                "players",
                others,
                to=player_id
            )

    except (TypeError, ValueError):
        return

@socketio.on("disconnect")
def disconnect():
    sid = request.sid

    if sid in players:
        name = players[sid]["name"]
        del players[sid]

        socketio.emit("player_left", sid)

        print(name, "şehirden ayrıldı!")

if __name__ == "__main__":
    socketio.run(
        app,
        host="0.0.0.0",
        port=int(os.environ.get("PORT", 5000))
    )
