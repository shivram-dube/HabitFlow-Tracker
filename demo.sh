#!/bin/bash
# HabitFlow — one-click demo launcher

DIR="$(cd "$(dirname "$0")" && pwd)"
cd "$DIR"

echo ""
echo "  ██╗  ██╗ █████╗ ██████╗ ██╗████████╗███████╗██╗      ██████╗ ██╗    ██╗"
echo "  ██║  ██║██╔══██╗██╔══██╗██║╚══██╔══╝██╔════╝██║     ██╔═══██╗██║    ██║"
echo "  ███████║███████║██████╔╝██║   ██║   █████╗  ██║     ██║   ██║██║ █╗ ██║"
echo "  ██╔══██║██╔══██║██╔══██╗██║   ██║   ██╔══╝  ██║     ██║   ██║██║███╗██║"
echo "  ██║  ██║██║  ██║██████╔╝██║   ██║   ██║     ███████╗╚██████╔╝╚███╔███╔╝"
echo "  ╚═╝  ╚═╝╚═╝  ╚═╝╚═════╝ ╚═╝   ╚═╝   ╚═╝     ╚══════╝ ╚═════╝  ╚══╝╚══╝ "
echo ""
echo "  Daily Streak Tracker — COMP9001 Final Project"
echo "  ─────────────────────────────────────────────"

# Activate venv
if [ ! -d "venv" ]; then
  echo "  [setup] Creating virtual environment..."
  python3 -m venv venv
fi

source venv/bin/activate

# Install deps if needed
if ! python3 -c "import flask" 2>/dev/null; then
  echo "  [setup] Installing dependencies..."
  pip install flask --quiet
fi

PORT=5050

# Kill anything already on the port
lsof -ti:$PORT | xargs kill -9 2>/dev/null || true
sleep 0.3

echo "  [start] http://localhost:$PORT"
echo "  [info]  Press Ctrl+C to stop"
echo ""

# Print goodbye when Ctrl+C is pressed
trap 'echo ""; echo "  [stop] Server stopped. Goodbye!"' INT TERM

# Open browser after 1.5 s (background only — exits on its own)
(sleep 1.5 && open "http://localhost:$PORT") &

# Flask runs in the FOREGROUND — Ctrl+C hits it directly and shuts it down
exec python3 app.py
