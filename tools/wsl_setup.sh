#!/usr/bin/env bash
set -euo pipefail

REPO_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
VENV_DIR="${VENV_DIR:-$HOME/.venv-zendure}"

if [[ "$(uname -r)" != *"microsoft"* && "$(uname -r)" != *"WSL"* ]]; then
  echo "This setup script is intended for WSL/Linux." >&2
  exit 2
fi

python3 -m venv --help >/dev/null 2>&1 || {
  echo "python3-venv is missing. Install it with: sudo apt-get install python3-venv python3-pip"
  exit 2
}

python3 -m venv "$VENV_DIR"

# The HAOS test harness requires Python 3.14. Use uv to install and select
# 3.14 without changing the system Python or the Windows Python environment.
"$VENV_DIR/bin/python" -m pip install --upgrade pip
"$VENV_DIR/bin/python" -m pip install uv
"$VENV_DIR/bin/uv" python install 3.14
"$VENV_DIR/bin/uv" venv --python 3.14 --clear "$VENV_DIR"

"$VENV_DIR/bin/python" -m ensurepip --upgrade
"$VENV_DIR/bin/python" -m pip install --upgrade pip
"$VENV_DIR/bin/python" -m pip install -r "$REPO_DIR/requirements-test.txt"
"$VENV_DIR/bin/python" -m pip install ruff==0.17.6 coverage==7.16.2 mypy==2.4.1
"$VENV_DIR/bin/python" -m pip check

printf '\nWSL environment ready: %s (%s)\n' "$VENV_DIR" "$("$VENV_DIR/bin/python" --version)"
printf 'Activate it with: source %s/bin/activate\n' "$VENV_DIR"
printf 'Run the suite with: %s/tools/wsl_test.sh\n' "$REPO_DIR"
