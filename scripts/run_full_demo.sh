#!/usr/bin/env bash
# Run every showcase scenario end-to-end. Useful as a smoke-test before release.
set -euo pipefail
SCRIPT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
PROJECT_ROOT="$(dirname "${SCRIPT_DIR}")"
cd "${PROJECT_ROOT}"

PYTHON="${PYTHON:-python3}"
PYTHONPATH="${PROJECT_ROOT}/src" "${PYTHON}" -m shadowaudit_showcase.cli
