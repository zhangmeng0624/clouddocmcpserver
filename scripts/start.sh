#!/usr/bin/env bash
set -euo pipefail

ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="${VENV_DIR:-$ROOT_DIR/.venv}"

cd "$ROOT_DIR"

if [ -f ".env" ]; then
  set -a
  # shellcheck disable=SC1091
  . ".env"
  set +a
fi

if [ ! -x "$VENV_DIR/bin/clouddoc-mcp-server" ]; then
  echo "Virtual environment is not ready. Run scripts/deploy.sh first." >&2
  exit 1
fi

exec "$VENV_DIR/bin/clouddoc-mcp-server"
