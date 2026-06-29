#!/usr/bin/env sh
set -eu

cd "$(dirname "$0")/.."

echo "Frontend typecheck:"
cd frontend
npm run typecheck

echo "Backend tests:"
cd ../backend
pytest
