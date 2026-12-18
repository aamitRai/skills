#!/usr/bin/env bash

set -euo pipefail

# Run from the project directory, even when this script is called elsewhere.
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
BACKEND_DIR="$SCRIPT_DIR/backend"
FRONTEND_DIR="$SCRIPT_DIR/frontend"
VENV_DIR="$BACKEND_DIR/venv"

cleanup() {
  echo "Stopping servers..."
  kill "${BACKEND_PID:-}" "${FRONTEND_PID:-}" 2>/dev/null || true
}

trap cleanup INT TERM EXIT

echo "Starting Skills app from: $SCRIPT_DIR"

command -v python3 >/dev/null || { echo "Python 3 is required but was not found." >&2; exit 1; }
command -v npm >/dev/null || { echo "npm (Node.js) is required but was not found." >&2; exit 1; }

if [[ ! -d "$VENV_DIR" ]]; then
  echo "Creating Python virtual environment..."
  python3 -m venv "$VENV_DIR"
fi

echo "Checking backend dependencies..."
"$VENV_DIR/bin/python" -m pip install -r "$BACKEND_DIR/requirements.txt"

if [[ ! -d "$FRONTEND_DIR/node_modules" ]]; then
  echo "Installing frontend dependencies..."
  if [[ -f "$FRONTEND_DIR/package-lock.json" ]]; then
    (cd "$FRONTEND_DIR" && npm ci)
  else
    (cd "$FRONTEND_DIR" && npm install)
  fi
fi

echo "Starting backend server..."
(cd "$BACKEND_DIR" && "$VENV_DIR/bin/python" -m uvicorn app.main:app --reload --port 8020) &
BACKEND_PID=$!

echo "Starting frontend dev server..."
(cd "$FRONTEND_DIR" && npm run dev) &
FRONTEND_PID=$!

echo "Backend PID: $BACKEND_PID"
echo "Frontend PID: $FRONTEND_PID"

if command -v xdg-open >/dev/null; then
  echo "Waiting for the frontend, then opening the browser..."
  for _ in {1..20}; do
    if curl --silent --output /dev/null http://127.0.0.1:5173; then
      xdg-open "http://localhost:5173" >/dev/null 2>&1 &
      break
    fi
    sleep 1
  done
fi

echo "Press Ctrl+C to stop all servers"

wait "$BACKEND_PID" "$FRONTEND_PID"
