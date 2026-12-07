"""Notes API - a small demo service used for the CI/CD labs.

Endpoints
  GET    /health              liveness check
  GET    /info                environment + version (set by env vars)
  GET    /notes               list notes (?limit=50)
  POST   /notes               create a note  {"title": "...", "body": "..."}
  GET    /notes/<id>          read one note
  GET    /notes/search?q=...  search notes by text
  DELETE /notes/<id>          delete a note (needs X-API-Key if APP_API_KEY is set)
  GET    /fib/<n>             deliberately slow Fibonacci (used in load tests)
"""
import hmac
import os
import threading

from flask import Flask, jsonify, request

MAX_TITLE = 100
MAX_BODY = 1000
MAX_FIB = 35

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


def fib(n):
    """Naive recursive Fibonacci. Slow on purpose - see Lab 5 step 8."""
    if n < 2:
        return n
    return fib(n - 1) + fib(n - 2)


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


@app.get("/notes/search")
def search_notes():
    query = request.args.get("q", "").strip().lower()
    if not query:
        return error("q is required", 400)
    with _lock:
        hits = [
            n
            for n in _notes.values()
            if query in n["title"].lower() or query in n["body"].lower()
        ]
    return jsonify(hits)


@app.get("/notes/<int:note_id>")
def get_note(note_id):
    with _lock:
        note = _notes.get(note_id)
    if note is None:
        return error("note not found", 404)
    return jsonify(note)


@app.delete("/notes/<int:note_id>")
def delete_note(note_id):
    expected = os.getenv("APP_API_KEY")
    if expected:
        supplied = request.headers.get("X-API-Key", "")
        if not hmac.compare_digest(supplied, expected):
            return error("invalid or missing API key", 401)
    with _lock:
        removed = _notes.pop(note_id, None)
    if removed is None:
        return error("note not found", 404)
    return "", 204


@app.get("/fib/<int:n>")
def fibonacci(n):
    if n > MAX_FIB:
        return error(f"n must be <= {MAX_FIB}", 400)
    return jsonify({"n": n, "fib": fib(n)})


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=int(os.getenv("PORT", "8000")))
