#!/usr/bin/env bash
set -euo pipefail

# Run from this script's directory
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
cd "$SCRIPT_DIR"

# Best-effort virtualenv activation
if [[ -f "$SCRIPT_DIR/.venv/bin/activate" ]]; then
  # shellcheck disable=SC1091
  source "$SCRIPT_DIR/.venv/bin/activate"
elif [[ -f "$SCRIPT_DIR/../.venvs/py312_default/bin/activate" ]]; then
  # shellcheck disable=SC1091
  source "$SCRIPT_DIR/../.venvs/py312_default/bin/activate"
fi

# Optional .env load (OPENAI_API_KEY, etc.)
if [[ -f "$SCRIPT_DIR/../.env" ]]; then
  set -a
  # shellcheck disable=SC1091
  source "$SCRIPT_DIR/../.env"
  set +a
fi

HOST="${HOST:-0.0.0.0}"
PORT="${PORT:-8000}"

echo "Starting agent_api on ${HOST}:${PORT}"
exec uvicorn agent_api:app --host "$HOST" --port "$PORT"

