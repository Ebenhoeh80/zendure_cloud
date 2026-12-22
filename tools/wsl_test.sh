#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="${VENV_DIR:-$HOME/.venv-zendure}"

if [[ ! -x "$VENV_DIR/bin/python" ]]; then
  echo "WSL virtual environment missing: $VENV_DIR"
  echo "Run: $REPO_DIR/tools/wsl_setup.sh"
  exit 2
fi

cd "$REPO_DIR"

"$VENV_DIR/bin/python" -m pip check
"$VENV_DIR/bin/python" -m ruff check custom_components tests tests_ha
"$VENV_DIR/bin/python" -m ruff format --check custom_components tests tests_ha
"$VENV_DIR/bin/python" -m pytest
"$VENV_DIR/bin/python" -m coverage erase
"$VENV_DIR/bin/python" -m coverage run --source=custom_components/zendure_cloud -m pytest tests tests_ha
"$VENV_DIR/bin/python" -m coverage report --fail-under=95
"$VENV_DIR/bin/python" -m coverage erase
"$VENV_DIR/bin/python" -m coverage run --source=custom_components/zendure_cloud/client -m pytest tests
"$VENV_DIR/bin/python" -m coverage report --fail-under=95
"$VENV_DIR/bin/python" -m mypy custom_components/zendure_cloud
