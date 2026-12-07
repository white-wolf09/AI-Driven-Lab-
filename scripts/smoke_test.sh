#!/usr/bin/env bash
# Usage: scripts/smoke_test.sh <base_url> [expected_version] [expected_environment]
# Retries /health for up to ~60s, then checks /info. Exits non-zero on any failure.
set -euo pipefail

BASE_URL="${1:?usage: smoke_test.sh <base_url> [expected_version] [expected_environment]}"
EXPECTED_VERSION="${2:-}"
EXPECTED_ENV="${3:-}"

echo "Waiting for ${BASE_URL}/health ..."
for i in $(seq 1 30); do
  if body=$(curl -fsS --max-time 5 "${BASE_URL}/health" 2>/dev/null) && echo "$body" | grep -q '"status":"ok"\|"status": "ok"'; then
    echo "Health OK after ${i} attempt(s): ${body}"
    break
  fi
  if [ "$i" -eq 30 ]; then
    echo "::error::App never became healthy at ${BASE_URL}"
    exit 1
  fi
  sleep 2
done

info=$(curl -fsS --max-time 5 "${BASE_URL}/info")
echo "Info: ${info}"

if [ -n "$EXPECTED_VERSION" ] && ! echo "$info" | grep -q "\"version\": *\"${EXPECTED_VERSION}\""; then
  echo "::error::Expected version ${EXPECTED_VERSION} but got: ${info}"
  exit 1
fi
if [ -n "$EXPECTED_ENV" ] && ! echo "$info" | grep -q "\"environment\": *\"${EXPECTED_ENV}\""; then
  echo "::error::Expected environment ${EXPECTED_ENV} but got: ${info}"
  exit 1
fi

# Functional check: create a note and read it back
created=$(curl -fsS --max-time 5 -X POST -H 'Content-Type: application/json' \
  -d '{"title":"smoke","body":"test"}' "${BASE_URL}/notes")
echo "Created: ${created}"
echo "$created" | grep -q '"title": *"smoke"'
echo "Smoke test passed"
