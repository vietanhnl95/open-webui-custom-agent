#!/usr/bin/env bash
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

if [[ -f "$SCRIPT_DIR/.venv/bin/activate" ]]; then
  source "$SCRIPT_DIR/.venv/bin/activate"
elif [[ -f "$SCRIPT_DIR/../.venvs/py312_default/bin/activate" ]]; then
  source "$SCRIPT_DIR/../.venvs/py312_default/bin/activate"
fi

PORT="${PORT:-5001}"
echo "Starting MLflow UI on http://localhost:${PORT}"
exec mlflow ui --backend-store-uri "sqlite:///$SCRIPT_DIR/mlflow.db" --host 0.0.0.0 --port "$PORT"
