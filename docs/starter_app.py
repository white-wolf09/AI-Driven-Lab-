"""Notes API - a small demo service used for the CI/CD labs.

Endpoints
  GET    /health              liveness check
  GET    /info                environment + version (set by env vars)
  GET    /notes               list notes (?limit=50)
  POST   /notes               create a note  {"title": "...", "body": "..."}
"""
import os
import threading

from flask import Flask, jsonify, request

MAX_TITLE = 100
MAX_BODY = 1000

app = Flask(__name__)

_lock = threading.Lock()
_notes = {}
_next_id = 1


def reset_store():
    """Empty the in-memory store (used by the tests)."""
    global _next_id
    with _lock:
        _notes.clear()
        _next_id = 1


def error(message, status):
    return jsonify({"error": message}), status


@app.errorhandler(404)
def not_found(_exc):
    return error("not found", 404)


@app.errorhandler(405)
def method_not_allowed(_exc):
    return error("method not allowed", 405)


@app.get("/health")
def health():
    return jsonify({"status": "ok"})


@app.get("/info")
def info():
    # Settings come from environment variables, never from the code.
    return jsonify(
        {
            "environment": os.getenv("APP_ENV", "local"),
            "version": os.getenv("APP_VERSION", "dev"),
            "api_key_configured": bool(os.getenv("APP_API_KEY")),
        }
    )


@app.get("/notes")
def list_notes():
    try:
        limit = int(request.args.get("limit", 50))
    except ValueError:
        return error("limit must be an integer", 400)
    if limit < 1:
        return error("limit must be at least 1", 400)
    with _lock:
        items = list(_notes.values())[:limit]
    return jsonify(items)


@app.post("/notes")
def create_note():
    global _next_id
    data = request.get_json(silent=True)
    if not isinstance(data, dict):
        return error("JSON object body required", 400)

    title = data.get("title")
    body = data.get("body", "")
    if not isinstance(title, str) or not title.strip():
        return error("title is required", 400)
    if not isinstance(body, str):
        return error("body must be a string", 400)
    title = title.strip()
    if len(title) > MAX_TITLE:
        return error("title too long", 400)
    if len(body) > MAX_BODY:
        return error("body too long", 400)

    with _lock:
        note = {"id": _next_id, "title": title, "body": body}
        _notes[_next_id] = note
        _next_id += 1
    return jsonify(note), 201


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
