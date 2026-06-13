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
from sd_service import (
    check_answer,
    complete_lesson,
    get_chapter,
    get_lesson,
    get_topics_with_progress,
)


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

    @app.route("/api/chapters/<slug>", methods=["GET"])
    def chapter(slug):
        data, err = get_chapter(slug, _user_id())
        if err:
            return jsonify({"error": err}), 404
        return jsonify(data)

    @app.route("/api/lessons/<slug>", methods=["GET"])
    def lesson(slug):
        data, err = get_lesson(slug, _user_id())
        if err:
            return jsonify({"error": err}), 404
        return jsonify(data)

    @app.route("/api/lessons/<slug>/answer", methods=["POST"])
    def lesson_answer(slug):
        body = request.get_json(silent=True) or {}
        question_id = body.get("question_id")
        choice_id = body.get("choice_id")
        if question_id is None or choice_id is None:
            return jsonify({"error": "question_id and choice_id required"}), 400
        try:
            qid, cid = int(question_id), int(choice_id)
        except (TypeError, ValueError):
            return jsonify({"error": "invalid ids"}), 400
        correct, correct_choice_id, explanation, err = check_answer(qid, cid)
        if err in ("question_not_found", "bad_choice"):
            return jsonify({"error": err}), 400
        return jsonify(
            {
                "correct": correct,
                "correct_choice_id": correct_choice_id,
                "explanation": explanation,
            }
        )

    @app.route("/api/lessons/<slug>/complete", methods=["POST"])
    def lesson_complete(slug):
        ok, err = complete_lesson(slug, _user_id())
        if err:
            return jsonify({"error": err}), 404
        return jsonify({"ok": ok})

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
