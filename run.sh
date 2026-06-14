#!/usr/bin/env bash
#
# One-command dev startup: seed the DB, start the Flask API, then run the Vite
# dev server. Stops the backend automatically when you exit (Ctrl-C).
#
set -euo pipefail

ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$ROOT"

PYTHON="${PYTHON:-python3}"

echo "==> Installing backend dependencies (if needed)"
"$PYTHON" -m pip install -q -r requirements.txt

echo "==> Seeding database"
"$PYTHON" backend/scripts/seed_sd.py

echo "==> Starting Flask API on http://127.0.0.1:${PORT:-5000}"
"$PYTHON" backend/app.py &
BACKEND_PID=$!

# Make sure the backend is stopped when this script exits.
cleanup() {
  echo
  echo "==> Stopping backend (pid $BACKEND_PID)"
  kill "$BACKEND_PID" 2>/dev/null || true
}
trap cleanup EXIT INT TERM

echo "==> Installing frontend dependencies (if needed)"
cd "$ROOT/frontend"
if [ ! -d node_modules ]; then
  npm install
fi

echo "==> Starting Vite dev server (http://localhost:5173)"
npm run dev
