# HabitFlow – Daily Streak Tracker

A modern, dark-themed web application for building and tracking daily habits with streak counters. Built with Python (Flask) and vanilla JavaScript as a COMP9001 final project.

**Live demo:** https://habit-flow-tracker-mu.vercel.app

---

## Features

- **Add habits** — create any habit you want to build
- **Mark done** — log today's completion and grow your streak
- **Streak tracking** — current streak 🔥 and all-time best streak per habit
- **Persistent storage** — habits saved in browser `localStorage` (works offline, no database needed)
- **Instant feedback** — toast notifications for every action
- **Responsive dark UI** — clean, modern interface that works on any screen size
- **Playwright tested** — 8 automated end-to-end tests covering all core flows
- **One-command demo** — `./demo.sh` launches the app and opens the browser automatically

---

## Tech Stack

| Layer      | Technology                        |
|------------|-----------------------------------|
| Backend    | Python 3.9 · Flask 3.1            |
| Frontend   | HTML5 · CSS3 · Vanilla JavaScript |
| Storage    | Browser `localStorage`            |
| Testing    | Playwright 1.60                   |
| Deployment | Vercel (serverless)               |

---

## Project Structure

```
HabitFlow-Tracker/
├── app.py               # Flask backend — serves the frontend
├── templates/
│   └── index.html       # Full dark-theme UI (HTML/CSS/JS + localStorage logic)
├── habit_tracker.py     # Original desktop GUI version (tkinter — for reference)
├── test_app.py          # Playwright tests — local Flask server
├── test_live.py         # Playwright tests — live Vercel deployment
├── demo.sh              # One-click demo launcher (starts server + opens browser)
├── requirements.txt     # Python dependencies
├── vercel.json          # Vercel deployment configuration
└── README.md
```

---

## Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/shivram-dube/HabitFlow-Tracker.git
cd HabitFlow-Tracker
```

### 2. Set up virtual environment

```bash
python3 -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
playwright install chromium     # for running tests
```

### 3. Run the app (one command)

```bash
./demo.sh
```

Or manually:

```bash
python3 app.py
# open http://localhost:5050
```

---

## Running Tests

### Local tests (spins up its own server)

```bash
python3 test_app.py
```

### Live tests (against the deployed Vercel URL)

```bash
python3 test_live.py
```

**Expected output:**

```
── HabitFlow Playwright Tests ──────────────────────
  ✅  Page loads with correct title
  ✅  Add habit
  ✅  Add second habit via Enter key
  ✅  Duplicate habit rejected
  ✅  Mark habit done — streak increments
  ✅  Cannot mark done twice in same day
  ✅  Delete habit
  ✅  Reset all clears habits

── Results: 8 passed, 0 failed ──────────────
```

---

## API Endpoints

The Flask backend is minimal — all habit logic lives in the browser. The single route serves the frontend:

| Method | Endpoint | Description       |
|--------|----------|-------------------|
| GET    | `/`      | Serve the web app |

> All CRUD operations (add, mark done, delete, reset) run entirely in JavaScript using `localStorage`, making the app fully functional on Vercel's serverless infrastructure without any database.

---

## Deploying to Vercel

```bash
npm i -g vercel
vercel
```

The included `vercel.json` handles routing automatically.

---

## Demo Script

```bash
./demo.sh
```

- Activates the virtual environment automatically
- Installs Flask if not already installed
- Clears port 5050 if in use
- Starts the server and opens your browser
- Press **Ctrl+C** to stop

---

## Author

**Shivram Dube** — COMP9001 Python Final Project
