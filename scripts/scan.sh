#!/usr/bin/env bash
# Scan any local repository via OrbStack/Docker (no local Python required).
set -euo pipefail

SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_DIR="$(cd "${SCRIPT_DIR}/.." && pwd)"

REPO_PATH="${1:-.}"
REPO_PATH="$(cd "${REPO_PATH}" && pwd)"
shift || true

export REPO_PATH

cd "${PROJECT_DIR}"

if ! docker compose version &>/dev/null; then
  echo "error: docker compose not found (install OrbStack or Docker Desktop)" >&2
  exit 1
fi

docker compose build --quiet 2>/dev/null || docker compose build

echo "Scanning: ${REPO_PATH}"
docker compose run --rm repomemory scan /workspace "$@"
