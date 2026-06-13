"""Flask API for the DDIA system design roadmap."""

from __future__ import annotations

import os
import sys
from pathlib import Path

_BACKEND = Path(__file__).resolve().parent
if str(_BACKEND) not in sys.path:
    sys.path.insert(0, str(_BACKEND))

from flask import Flask, jsonify, request, send_from_directory
from flask_cors import CORS

from models import connect, init_schema
from sd_service import get_topics_with_progress, grade_answer, save_progress, start_sd_quiz


def _user_id() -> str:
    return (request.headers.get("X-User-Id") or "anonymous").strip() or "anonymous"


def create_app() -> Flask:
    static_folder = Path(__file__).resolve().parents[1] / "frontend" / "dist"
    app = Flask(__name__, static_folder=str(static_folder), static_url_path="")
    origins = os.environ.get(
        "CORS_ORIGINS",
        "http://localhost:5173,http://127.0.0.1:5173",
    ).split(",")
    CORS(app, resources={r"/api/*": {"origins": [o.strip() for o in origins if o.strip()]}})

    @app.route("/api/health")
    def health():
        return jsonify({"ok": True})

    @app.route("/api/topics", methods=["GET"])
    def topics():
        return jsonify({"topics": get_topics_with_progress(_user_id())})

    @app.route("/api/quiz/start", methods=["POST"])
    def quiz_start():
        body = request.get_json(silent=True) or {}
        slug = (body.get("topic_slug") or "").strip()
        if not slug:
            return jsonify({"error": "topic_slug required"}), 400
        data, err = start_sd_quiz(slug, _user_id())
        if err:
            code = 404 if err == "Topic not found" else 400
            return jsonify({"error": err}), code
        return jsonify(data)

    @app.route("/api/quiz/answer", methods=["POST"])
    def quiz_answer():
        body = request.get_json(silent=True) or {}
        session_id = body.get("session_id")
        question_index = body.get("question_index")
        selected_index = body.get("selected_index")
        if session_id is None or question_index is None or selected_index is None:
            return jsonify({"error": "session_id, question_index, selected_index required"}), 400
        try:
            qi, si = int(question_index), int(selected_index)
        except (TypeError, ValueError):
            return jsonify({"error": "invalid indices"}), 400
        correct, correct_index, explanation, err = grade_answer(session_id, qi, si)
        if err == "invalid_or_expired_session":
            return jsonify({"error": err}), 410
        if err == "bad_question_index":
            return jsonify({"error": err}), 400
        return jsonify({"correct": correct, "correct_index": correct_index, "explanation": explanation})

    @app.route("/api/quiz/complete", methods=["POST"])
    def quiz_complete():
        body = request.get_json(silent=True) or {}
        session_id = body.get("session_id")
        score = body.get("score")
        total = body.get("total")
        if session_id is None or score is None or total is None:
            return jsonify({"error": "session_id, score, total required"}), 400
        save_progress(session_id, int(score), int(total), _user_id())
        return jsonify({"ok": True})

    conn = connect()
    init_schema(conn)
    conn.close()

    @app.route("/", defaults={"path": ""})
    @app.route("/<path:path>")
    def spa_index(path):
        index = Path(app.static_folder) / "index.html"
        if index.exists():
            return send_from_directory(app.static_folder, "index.html")
        return jsonify({"error": "Frontend not built. Run: cd frontend && npm run build"}), 404

    return app


app = create_app()

if __name__ == "__main__":
    port = int(os.environ.get("PORT", "5000"))
    app.run(host="0.0.0.0", port=port, debug=False)
