#!/usr/bin/env bash
set -euo pipefail
cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.."

case "${1:-}" in
  --check-only) exec python3 tools/doctor.py ;;
  ""|--with-whisper) ;;
  *) printf 'Usage: %s [--check-only|--with-whisper]\n' "$0" >&2; exit 2 ;;
esac

python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt kokoro soundfile 'misaki[en]'
if [[ "${1:-}" == "--with-whisper" ]]; then
  .venv/bin/python -m pip install faster-whisper
fi
.venv/bin/python tools/doctor.py
