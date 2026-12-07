import os
from unittest.mock import patch

import pytest

import app as app_module


@pytest.fixture(autouse=True)
def clean_store():
    app_module.reset_store()
    yield
    app_module.reset_store()


@pytest.fixture
def client():
    app_module.app.config["TESTING"] = True
    return app_module.app.test_client()


def make_note(client, title="Shopping", body="milk and eggs"):
    return client.post("/notes", json={"title": title, "body": body})


# ---------- core function ----------
@pytest.mark.parametrize("n, expected", [(0, 0), (1, 1), (2, 1), (10, 55), (20, 6765)])
def test_fib_values(n, expected):
    assert app_module.fib(n) == expected


# ---------- health / info ----------
def test_health(client):
    res = client.get("/health")
    assert res.status_code == 200
    assert res.get_json() == {"status": "ok"}


def test_info_defaults(client):
    with patch.dict(os.environ, {}, clear=True):
        data = client.get("/info").get_json()
    assert data == {"environment": "local", "version": "dev", "api_key_configured": False}


def test_info_reads_environment_variables(client):
    env = {"APP_ENV": "staging", "APP_VERSION": "abc123", "APP_API_KEY": "s3cret"}
    with patch.dict(os.environ, env):
        data = client.get("/info").get_json()
    assert data["environment"] == "staging"
    assert data["version"] == "abc123"
    assert data["api_key_configured"] is True
    assert "s3cret" not in str(data)  # the secret itself is never returned


# ---------- create ----------
def test_create_note(client):
    res = make_note(client)
    assert res.status_code == 201
    assert res.get_json() == {"id": 1, "title": "Shopping", "body": "milk and eggs"}


def test_create_note_without_body_defaults_to_empty(client):
    res = client.post("/notes", json={"title": "Only title"})
    assert res.status_code == 201
    assert res.get_json()["body"] == ""


def test_create_note_trims_title_and_accepts_special_characters(client):
    res = client.post("/notes", json={"title": "  <b>Héllo & 你好</b>  "})
    assert res.status_code == 201
    assert res.get_json()["title"] == "<b>Héllo & 你好</b>"


@pytest.mark.parametrize(
    "payload",
    [
        {},
        {"title": ""},
        {"title": "   "},
        {"title": None},
        {"title": 123},
        {"title": "ok", "body": 5},
        {"title": "x" * 101},
        {"title": "ok", "body": "y" * 1001},
    ],
)
def test_create_note_rejects_invalid_input(client, payload):
    res = client.post("/notes", json=payload)
    assert res.status_code == 400
    assert "error" in res.get_json()


def test_create_note_rejects_non_json_body(client):
    res = client.post("/notes", data="not json", content_type="text/plain")
    assert res.status_code == 400


def test_create_note_rejects_json_list(client):
    assert client.post("/notes", json=[1, 2, 3]).status_code == 400


def test_create_note_accepts_maximum_lengths(client):
    res = client.post("/notes", json={"title": "x" * 100, "body": "y" * 1000})
    assert res.status_code == 201


# ---------- list / get ----------
def test_list_empty(client):
    assert client.get("/notes").get_json() == []


def test_list_respects_limit(client):
    for i in range(5):
        make_note(client, title=f"note {i}")
    assert len(client.get("/notes?limit=2").get_json()) == 2
    assert len(client.get("/notes").get_json()) == 5


@pytest.mark.parametrize("limit", ["abc", "0", "-3"])
def test_list_rejects_bad_limit(client, limit):
    assert client.get(f"/notes?limit={limit}").status_code == 400


def test_get_note(client):
    make_note(client)
    res = client.get("/notes/1")
    assert res.status_code == 200
    assert res.get_json()["title"] == "Shopping"


def test_get_missing_note_returns_404(client):
    res = client.get("/notes/999")
    assert res.status_code == 404
    assert res.get_json() == {"error": "note not found"}


# ---------- search ----------
def test_search_matches_title_and_body_case_insensitive(client):
    make_note(client, title="Groceries", body="Buy MILK")
    make_note(client, title="Work", body="email boss")
    assert len(client.get("/notes/search?q=milk").get_json()) == 1
    assert len(client.get("/notes/search?q=WORK").get_json()) == 1
    assert client.get("/notes/search?q=nothing").get_json() == []


@pytest.mark.parametrize("url", ["/notes/search", "/notes/search?q=", "/notes/search?q=%20"])
def test_search_requires_query(client, url):
    assert client.get(url).status_code == 400


# ---------- delete + API key ----------
def test_delete_without_api_key_configured(client):
    make_note(client)
    with patch.dict(os.environ, {}, clear=True):
        assert client.delete("/notes/1").status_code == 204
    assert client.get("/notes/1").status_code == 404


def test_delete_missing_note(client):
    with patch.dict(os.environ, {}, clear=True):
        assert client.delete("/notes/42").status_code == 404


def test_delete_requires_correct_api_key_when_configured(client):
    make_note(client)
    with patch.dict(os.environ, {"APP_API_KEY": "topsecret"}):
        assert client.delete("/notes/1").status_code == 401
        assert client.delete("/notes/1", headers={"X-API-Key": "wrong"}).status_code == 401
        assert client.delete("/notes/1", headers={"X-API-Key": "topsecret"}).status_code == 204


# ---------- fibonacci ----------
def test_fib_endpoint(client):
    assert client.get("/fib/10").get_json() == {"n": 10, "fib": 55}


def test_fib_zero(client):
    assert client.get("/fib/0").get_json() == {"n": 0, "fib": 0}


def test_fib_too_large_is_rejected(client):
    res = client.get("/fib/36")
    assert res.status_code == 400
    assert "error" in res.get_json()


@pytest.mark.parametrize("path", ["/fib/-1", "/fib/abc", "/fib/1.5"])
def test_fib_invalid_path_returns_404(client, path):
    assert client.get(path).status_code == 404


# ---------- generic errors ----------
def test_unknown_route_returns_json_404(client):
    res = client.get("/nope")
    assert res.status_code == 404
    assert res.get_json() == {"error": "not found"}


def test_wrong_method_returns_405(client):
    res = client.put("/health")
    assert res.status_code == 405
    assert res.get_json() == {"error": "method not allowed"}
