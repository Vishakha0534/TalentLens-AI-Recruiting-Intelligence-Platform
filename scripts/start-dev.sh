#!/bin/bash
set -e

# Make sure env matches
if [ ! -f .env ]; then
  cp .env.example .env
fi

# Clean terminate helper
trap "kill 0" EXIT

# Start backend FastAPI
echo "Starting Backend FastAPI on port 8000..."
VENV_PATH=".venv"
if [[ "$PWD" == *:* ]]; then
  VENV_PATH="$HOME/talentlens_venv"
fi
"$VENV_PATH/bin/uvicorn" backend.app.main:app --reload --host 0.0.0.0 --port 8000 &

# Start frontend Vite
echo "Starting Frontend React Vite on port 5173..."
cd frontend && npm run dev &

# Wait for both background jobs
wait
