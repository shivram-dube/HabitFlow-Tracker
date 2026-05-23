"""
HabitFlow - Daily Habit Streak Tracker
COMP9001 Python Final Project — Flask Web App
"""

from flask import Flask, render_template, request, jsonify
import json
from datetime import date, timedelta
from typing import Optional
import os

app = Flask(__name__)

DATA_FILE = "habits_data.json"


# ── Data layer ─────────────────────────────────────────────────────────────────
class Habit:
    def __init__(self, name: str):
        self.name            = name.strip()
        self.current_streak  = 0
        self.best_streak     = 0
        self.last_completed: Optional[str] = None

    def to_dict(self):
        return {
            "name": self.name,
            "current_streak": self.current_streak,
            "best_streak": self.best_streak,
            "last_completed": self.last_completed,
        }

    @classmethod
    def from_dict(cls, d):
        h = cls(d["name"])
        h.current_streak = d.get("current_streak", 0)
        h.best_streak    = d.get("best_streak", 0)
        h.last_completed = d.get("last_completed")
        return h


class HabitTracker:
    def __init__(self):
        self.habits: dict[str, Habit] = {}
        self._load()

    def add(self, name: str):
        name = name.strip()
        if not name:
            raise ValueError("Habit name cannot be empty.")
        if name in self.habits:
            raise ValueError(f"'{name}' already exists.")
        self.habits[name] = Habit(name)
        self._save()

    def mark_done(self, name: str):
        h = self.habits.get(name)
        if not h:
            raise ValueError("Habit not found.")
        today     = date.today().isoformat()
        yesterday = (date.today() - timedelta(days=1)).isoformat()
        if h.last_completed == today:
            raise ValueError("Already marked done today!")
        h.current_streak = (h.current_streak + 1
                            if h.last_completed == yesterday else 1)
        h.best_streak    = max(h.best_streak, h.current_streak)
        h.last_completed = today
        self._save()

    def delete(self, name: str):
        self.habits.pop(name, None)
        self._save()

    def reset_all(self):
        self.habits.clear()
        self._save()

    def all(self):
        return [h.to_dict() for h in self.habits.values()]

    def _save(self):
        with open(DATA_FILE, "w") as f:
            json.dump({n: h.to_dict() for n, h in self.habits.items()}, f, indent=4)

    def _load(self):
        if not os.path.exists(DATA_FILE):
            return
        try:
            with open(DATA_FILE) as f:
                for d in json.load(f).values():
                    h = Habit.from_dict(d)
                    self.habits[h.name] = h
        except Exception:
            pass


tracker = HabitTracker()


# ── Routes ─────────────────────────────────────────────────────────────────────
@app.route("/")
def index():
    return render_template("index.html")

@app.route("/api/habits", methods=["GET"])
def get_habits():
    return jsonify(tracker.all())

@app.route("/api/habits", methods=["POST"])
def add_habit():
    name = request.json.get("name", "")
    try:
        tracker.add(name)
        return jsonify({"ok": True})
    except ValueError as e:
        return jsonify({"ok": False, "error": str(e)}), 400

@app.route("/api/habits/<name>/done", methods=["POST"])
def mark_done(name):
    try:
        tracker.mark_done(name)
        return jsonify({"ok": True})
    except ValueError as e:
        return jsonify({"ok": False, "error": str(e)}), 400

@app.route("/api/habits/<name>", methods=["DELETE"])
def delete_habit(name):
    tracker.delete(name)
    return jsonify({"ok": True})

@app.route("/api/habits/reset", methods=["POST"])
def reset_all():
    tracker.reset_all()
    return jsonify({"ok": True})


if __name__ == "__main__":
    app.run(debug=False, port=5050)
