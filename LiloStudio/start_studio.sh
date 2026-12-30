#!/usr/bin/env bash
set -euo pipefail
cd "$(dirname "$0")/studio-manager/backend"
echo "Starting Lilo Studio Manager on http://127.0.0.1:8787"
exec .venv/bin/uvicorn main:app --host 127.0.0.1 --port 8787
