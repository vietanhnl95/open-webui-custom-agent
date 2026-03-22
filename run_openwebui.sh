#!/usr/bin/env bash
set -euo pipefail

PORT="${PORT:-3000}"
echo "Starting Open WebUI on http://localhost:${PORT}"
exec open-webui serve --port "$PORT"
