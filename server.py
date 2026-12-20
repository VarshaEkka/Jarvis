from flask import Flask, request, jsonify, send_from_directory
from pathlib import Path

from core.assistant import process_command

ROOT = Path(__file__).resolve().parent
FRONTEND_DIST = ROOT / "frontend" / "jarvis" / "dist"

app = Flask(__name__)


@app.route("/api/chat", methods=["POST"])
def chat():
    data = request.get_json(silent=True) or {}
    command = data.get("command", "").strip()

    if not command:
        return jsonify({"error": "Please enter a message."}), 400

    try:
        response = process_command(command)
        return jsonify({"response": response})

    except Exception as error:
        print("BACKEND ERROR:", error)
        return jsonify({
            "error": "Something went wrong while processing your request."
        }), 500


@app.route("/api/voice/events", methods=["GET"])
def voice_events():
    voice = app.config.get("voice_engine")

    if voice is None:
        return jsonify({"events": []})

    return jsonify({"events": voice.get_events()})


@app.route("/", defaults={"path": ""})
@app.route("/<path:path>")
def serve_frontend(path):
    requested_file = FRONTEND_DIST / path

    if path and requested_file.is_file():
        return send_from_directory(FRONTEND_DIST, path)

    return send_from_directory(FRONTEND_DIST, "index.html")


if __name__ == "__main__":
    print("JARVIS backend is online.")
    app.run(
        host="127.0.0.1",
        port=5000,
        debug=False,
        use_reloader=False
    )
