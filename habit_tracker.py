"""
HabitFlow - Daily Habit Streak Tracker
COMP9001 Python Final Project
"""

import customtkinter as ctk
from tkinter import messagebox
import json
from datetime import date, timedelta
from typing import Optional
import os

ctk.set_appearance_mode("dark")
ctk.set_default_color_theme("blue")

BG_BASE    = "#161925"
BG_CARD    = "#1E2130"
BG_ALT     = "#252A3A"
ACCENT     = "#3B8ED0"
SUCCESS    = "#3DBE6C"
DANGER     = "#E05252"
NEUTRAL    = "#555B6E"
FG_PRIMARY = "#E8ECF4"
FG_MUTED   = "#8892A4"


# ── Data layer ─────────────────────────────────────────────────────────────────
class Habit:
    def __init__(self, name: str):
        self.name            = name.strip()
        self.current_streak  = 0
        self.best_streak     = 0
        self.last_completed: Optional[str] = None

    def to_dict(self):
        return {"name": self.name, "current_streak": self.current_streak,
                "best_streak": self.best_streak, "last_completed": self.last_completed}

    @classmethod
    def from_dict(cls, d):
        h = cls(d["name"])
        h.current_streak = d.get("current_streak", 0)
        h.best_streak    = d.get("best_streak", 0)
        h.last_completed = d.get("last_completed")
        return h


class HabitTracker:
    FILE = "habits_data.json"

    def __init__(self):
        self.habits: dict[str, Habit] = {}
        self._load()

    def add(self, name: str):
        name = name.strip()
        if not name:            raise ValueError("Habit name cannot be empty.")
        if name in self.habits: raise ValueError(f"'{name}' already exists.")
        self.habits[name] = Habit(name)

    def mark_done(self, name: str):
        h = self.habits.get(name)
        if not h: raise ValueError("Habit not found.")
        today     = date.today().isoformat()
        yesterday = (date.today() - timedelta(days=1)).isoformat()
        if h.last_completed == today:
            raise ValueError("Already marked done today!")
        h.current_streak = (h.current_streak + 1
                            if h.last_completed == yesterday else 1)
        h.best_streak    = max(h.best_streak, h.current_streak)
        h.last_completed = today

    def delete(self, name: str): self.habits.pop(name, None)
    def reset_all(self):         self.habits.clear()
    def all(self):               return list(self.habits.values())

    def save(self):
        try:
            with open(self.FILE, "w") as f:
                json.dump({n: h.to_dict() for n, h in self.habits.items()}, f, indent=4)
        except Exception:
            pass

    def _load(self):
        if not os.path.exists(self.FILE): return
        try:
            with open(self.FILE) as f:
                for d in json.load(f).values():
                    h = Habit.from_dict(d)
                    self.habits[h.name] = h
        except Exception:
            pass


# ── Habit row card ─────────────────────────────────────────────────────────────
class HabitRow(ctk.CTkFrame):
    def __init__(self, master, habit: Habit, alt: bool, on_select, **kw):
        self._bg = BG_ALT if alt else BG_CARD
        super().__init__(master, fg_color=self._bg, corner_radius=10, **kw)
        self.habit      = habit
        self.selected   = False
        self._on_select = on_select

        self.columnconfigure((0, 1, 2, 3), weight=1)
        icon = "🔥" if habit.current_streak > 0 else "💤"
        last = habit.last_completed or "Never"

        ctk.CTkLabel(self, text=habit.name, font=("Inter", 13, "bold"),
                     text_color=FG_PRIMARY, anchor="w").grid(
            row=0, column=0, padx=(18, 8), pady=14, sticky="w")
        ctk.CTkLabel(self, text=f"{icon}  {habit.current_streak} day(s)",
                     font=("Inter", 12), text_color=ACCENT).grid(row=0, column=1)
        ctk.CTkLabel(self, text=f"Best: {habit.best_streak}",
                     font=("Inter", 12), text_color=FG_MUTED).grid(row=0, column=2)
        ctk.CTkLabel(self, text=last, font=("Inter", 11),
                     text_color=FG_MUTED, anchor="e").grid(
            row=0, column=3, padx=(8, 18), sticky="e")

        for w in (self, *self.winfo_children()):
            w.bind("<Button-1>", self._click)

    def _click(self, *_):
        self._on_select(self)

    def set_selected(self, on: bool):
        self.selected = on
        self.configure(border_width=2 if on else 0,
                       border_color=ACCENT if on else self._bg)


# ── App ────────────────────────────────────────────────────────────────────────
class HabitApp:
    def __init__(self):
        self.tracker = HabitTracker()
        self._selected_row: Optional[HabitRow] = None
        self._rows: list[HabitRow] = []

        self.root = ctk.CTk()
        self.root.title("HabitFlow – Streak Tracker")
        self.root.geometry("880x620")
        self.root.minsize(700, 500)
        self.root.configure(fg_color=BG_BASE)
        self.root.protocol("WM_DELETE_WINDOW", self._save_exit)

        self._build_ui()
        self._refresh()

    def run(self):
        self.root.mainloop()

    # ── Build ──────────────────────────────────────────────────────────────
    def _build_ui(self):
        # Header
        hdr = ctk.CTkFrame(self.root, fg_color=BG_CARD, corner_radius=0, height=64)
        hdr.pack(fill="x")
        hdr.pack_propagate(False)

        ctk.CTkLabel(hdr, text="HabitFlow", font=("Inter", 26, "bold"),
                     text_color=FG_PRIMARY).pack(side="left", padx=28, pady=16)
        ctk.CTkLabel(hdr, text="Daily Streak Tracker", font=("Inter", 13),
                     text_color=FG_MUTED).pack(side="left", pady=(18, 0))
        ctk.CTkLabel(hdr, text=date.today().strftime("%B %d, %Y"),
                     font=("Inter", 12), text_color=FG_MUTED).pack(
            side="right", padx=28, pady=(18, 0))

        # Add-habit bar
        add = ctk.CTkFrame(self.root, fg_color=BG_CARD, corner_radius=14)
        add.pack(fill="x", padx=24, pady=(16, 0))

        self.entry = ctk.CTkEntry(
            add, placeholder_text="Type a new habit and press Enter…",
            font=("Inter", 13), height=44, corner_radius=10,
            fg_color=BG_ALT, border_color=NEUTRAL, text_color=FG_PRIMARY)
        self.entry.pack(side="left", fill="x", expand=True, padx=(14, 10), pady=12)
        self.entry.bind("<Return>", lambda _: self._add_habit())

        ctk.CTkButton(
            add, text="+ Add Habit", font=("Inter", 13, "bold"),
            height=44, corner_radius=10, width=140,
            fg_color=SUCCESS, hover_color="#2EA85A",
            command=self._add_habit).pack(side="left", padx=(0, 14), pady=12)

        # Column headers
        col_hdr = ctk.CTkFrame(self.root, fg_color="transparent")
        col_hdr.pack(fill="x", padx=24, pady=(10, 2))
        col_hdr.columnconfigure((0, 1, 2, 3), weight=1)

        for i, txt in enumerate(["Habit", "Current Streak", "Best Streak", "Last Done"]):
            ctk.CTkLabel(col_hdr, text=txt, font=("Inter", 11, "bold"),
                         text_color=FG_MUTED,
                         anchor="w" if i == 0 else "center").grid(
                row=0, column=i, padx=(18 if i == 0 else 8, 8),
                pady=(2, 4), sticky="ew")

        # Scrollable habit list
        self.scroll = ctk.CTkScrollableFrame(
            self.root, fg_color=BG_BASE, corner_radius=0, border_width=0)
        self.scroll.pack(fill="both", expand=True, padx=24, pady=(0, 4))
        self.scroll.columnconfigure(0, weight=1)

        # Action buttons
        btn_bar = ctk.CTkFrame(self.root, fg_color=BG_CARD, corner_radius=0)
        btn_bar.pack(fill="x", side="bottom")

        for label, fg, hover, cmd in [
            ("✔  Mark Done",   ACCENT,    "#2D70B0", self._mark_done),
            ("✕  Delete",      DANGER,    "#B83A3A", self._delete),
            ("↺  Refresh",     NEUTRAL,   "#444A5C", self._refresh),
            ("⚠  Reset All",   "#7B5EA7", "#5E4480", self._reset_all),
            ("⬡  Save & Exit", "#D97B2B", "#B05C1A", self._save_exit),
        ]:
            ctk.CTkButton(
                btn_bar, text=label, font=("Inter", 12, "bold"),
                height=40, corner_radius=8, fg_color=fg, hover_color=hover,
                command=cmd).pack(side="left", fill="x", expand=True,
                                  padx=8, pady=10)

    # ── Habit list ─────────────────────────────────────────────────────────
    def _refresh(self, *_):
        self._selected_row = None
        for w in self.scroll.winfo_children():
            w.destroy()
        self._rows.clear()

        habits = self.tracker.all()
        if not habits:
            ctk.CTkLabel(self.scroll,
                         text="No habits yet — add one above!",
                         font=("Inter", 14), text_color=FG_MUTED).grid(
                row=0, column=0, pady=50)
            return

        for i, habit in enumerate(habits):
            row = HabitRow(self.scroll, habit, alt=(i % 2 == 1),
                           on_select=self._select_row)
            row.grid(row=i, column=0, sticky="ew", pady=(0, 5))
            self._rows.append(row)

    def _select_row(self, row: HabitRow):
        if self._selected_row and self._selected_row is not row:
            self._selected_row.set_selected(False)
        row.set_selected(not row.selected)
        self._selected_row = row if row.selected else None

    def _selected_name(self) -> Optional[str]:
        return self._selected_row.habit.name if self._selected_row else None

    # ── Actions ────────────────────────────────────────────────────────────
    def _add_habit(self):
        name = self.entry.get().strip()
        try:
            self.tracker.add(name)
            self.entry.delete(0, "end")
            self._refresh()
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _mark_done(self):
        name = self._selected_name()
        if not name:
            messagebox.showwarning("No selection", "Click a habit row first."); return
        try:
            self.tracker.mark_done(name)
            self._refresh()
            messagebox.showinfo("Great work!", f"'{name}' marked done today! 🔥")
        except ValueError as e:
            messagebox.showerror("Error", str(e))

    def _delete(self):
        name = self._selected_name()
        if not name:
            messagebox.showwarning("No selection", "Click a habit row first."); return
        if messagebox.askyesno("Delete", f"Permanently delete '{name}'?"):
            self.tracker.delete(name); self._refresh()

    def _reset_all(self):
        if messagebox.askyesno("Reset All",
                               "Clear ALL habits and streaks?\nThis cannot be undone!"):
            self.tracker.reset_all(); self._refresh()

    def _save_exit(self):
        self.tracker.save(); self.root.destroy()


if __name__ == "__main__":
    app = HabitApp()
    app.run()
