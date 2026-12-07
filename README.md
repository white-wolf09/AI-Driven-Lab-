# Notes API

[![CI](https://github.com/YOUR_USER/YOUR_REPO/actions/workflows/ci.yml/badge.svg?branch=main)](https://github.com/YOUR_USER/YOUR_REPO/actions/workflows/ci.yml)

A small REST API for notes, built with Flask. It exists to demonstrate a full CI/CD pipeline
(tests, Docker, GitHub Container Registry, load testing, staged deployment). See [PIPELINE.md](PIPELINE.md).

## Endpoints

| Method | Path | Description |
|--------|------|-------------|
| GET | `/health` | Liveness check |
| GET | `/info` | Environment name, version (commit SHA), whether an API key is configured |
| GET | `/notes?limit=50` | List notes |
| POST | `/notes` | Create a note: `{"title": "...", "body": "..."}` |
| GET | `/notes/<id>` | Read one note |
| GET | `/notes/search?q=text` | Search title and body |
| DELETE | `/notes/<id>` | Delete a note (needs header `X-API-Key` when `APP_API_KEY` is set) |
| GET | `/fib/<n>` | Deliberately slow Fibonacci, used by the load tests |

## Configuration (environment variables)

| Variable | Default | Meaning |
|----------|---------|---------|
| `APP_ENV` | `local` | Name of the environment (staging, production...) |
| `APP_VERSION` | `dev` | Set at image build time to the commit SHA |
| `APP_API_KEY` | *(unset)* | **Secret.** When set, `DELETE` requires this value in `X-API-Key` |
| `PORT` | `8000` | Only used by `python app.py` |

## Run locally

```bash
python -m venv .venv && source .venv/bin/activate     # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
python app.py                                           # http://localhost:8000/health
pytest --cov                                            # run the tests
flake8 .                                                # lint
```

## Run with Docker

```bash
docker build -t notes-api .
docker run -p 8000:8000 -e APP_ENV=local -e APP_API_KEY=changeme notes-api
curl http://localhost:8000/health
```

Run the published image:

```bash
docker pull ghcr.io/YOUR_USER/YOUR_REPO:latest
docker run -p 8000:8000 ghcr.io/YOUR_USER/YOUR_REPO:latest
```

## Load test

```bash
k6 run -e SCENARIO=baseline loadtest/load.js     # scenarios: ci, baseline, stress, spike, soak
```
# AI-Driven-Lab-
