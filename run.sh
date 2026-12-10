#!/bin/zsh
cd "$(dirname "$0")"
export PYTHONPATH="$PWD"
# Uses the project venv; run `uv sync` once to create it.
if ! [[ -x .venv/bin/python ]] || ! .venv/bin/python -c "import telethon, uvicorn, starlette, dotenv" 2>/dev/null; then
  if command -v uv >/dev/null; then
    uv sync --frozen --no-dev || exit 1
  else
    echo "Missing .venv: install uv (https://docs.astral.sh/uv/) and run: uv sync" >&2
    exit 1
  fi
fi
PY=.venv/bin/python

if [[ "${1:-}" == "login" ]]; then
  exec "$PY" -m instnict_gateway.login
fi
exec "$PY" -m instnict_gateway "$@"
