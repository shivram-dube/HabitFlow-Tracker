# HabitFlow – Daily Streak Tracker

A modern dark-themed web application for tracking daily habits and streaks, built with Python (Flask) and vanilla JavaScript.

---

## Features

- **Add habits** — create any habit you want to build
- **Mark done** — log completion for today and watch your streak grow
- **Streak tracking** — current streak and all-time best streak per habit
- **Persistent storage** — habits saved to JSON between sessions
- **Clean dark UI** — responsive, modern interface with instant feedback toasts
- **Playwright tested** — 8 automated end-to-end tests covering all core flows

---

## Tech Stack

| Layer    | Technology              |
|----------|-------------------------|
| Backend  | Python 3.9 · Flask      |
| Frontend | HTML · CSS · Vanilla JS |
| Testing  | Playwright              |
| Deploy   | Vercel                  |

---

## Getting Started

### 1. Clone the repo

```bash
git clone https://github.com/shivram-dube/HabitFlow-Tracker.git
cd HabitFlow-Tracker
```

### 2. Create a virtual environment and install dependencies

```bash
python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

### 3. Run locally

```bash
python app.py
```

Open [http://localhost:5050](http://localhost:5050) in your browser.

---

## Running Tests

```bash
pip install playwright
playwright install chromium
python test_app.py
```

All 8 Playwright tests should pass:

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

## Project Structure

```
HabitFlow-Tracker/
├── app.py               # Flask backend — habit logic + REST API
├── templates/
│   └── index.html       # Dark-theme frontend (HTML/CSS/JS)
├── test_app.py          # Playwright end-to-end tests
├── requirements.txt     # Python dependencies
├── vercel.json          # Vercel deployment config
└── README.md
```

---

## API Endpoints

| Method | Endpoint                    | Description          |
|--------|-----------------------------|----------------------|
| GET    | `/api/habits`               | List all habits      |
| POST   | `/api/habits`               | Add a new habit      |
| POST   | `/api/habits/<name>/done`   | Mark habit done today|
| DELETE | `/api/habits/<name>`        | Delete a habit       |
| POST   | `/api/habits/reset`         | Reset all habits     |

---

## Deploying to Vercel

```bash
npm i -g vercel
vercel
```

> **Note:** Vercel's serverless environment has an ephemeral filesystem — `habits_data.json` will not persist between deployments. For production persistence, replace the JSON file storage with a database (e.g. PlanetScale, Supabase, or MongoDB Atlas).

---

## License

MIT — free to use and modify.
