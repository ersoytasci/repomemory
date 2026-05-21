#!/usr/bin/env bash
# Install RepoMemory post-commit hook on a target git repo.
set -euo pipefail

TARGET="${1:-.}"
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
export REPOMEMORY_HOME="$(cd "${SCRIPT_DIR}/.." && pwd)"

cd "${REPOMEMORY_HOME}"
docker compose build --quiet 2>/dev/null || docker compose build

export REPO_PATH="$(cd "${TARGET}" && pwd)"
docker compose run --rm repomemory install-hook /workspace --repomemory-home "${REPOMEMORY_HOME}"

echo "Done. Commits in ${TARGET} will refresh .memory/ automatically."
