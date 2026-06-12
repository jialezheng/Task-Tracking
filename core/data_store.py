"""
core/data_store.py — Local JSON data layer for STUDY TRACKING.

Manages three data files:
  data/activities.json   — all completed activity sessions, organized by date
  data/learn_log.json    — lesson entries with recurrence tracking
  data/review_log.json   — AAR reviews, one per closed day

Data shapes:
  Activity session:
    {
      "id":          "uuid string",
      "date":        "YYYY-MM-DD",
      "name":        "Task name",
      "code":        "L" | "T" | "R" | "M" | "P" | "X",
      "color":       "#hex",
      "start":       "HH:MM",   (24h)
      "end":         "HH:MM",   (24h)
      "minutes":     int,
      "points":      int,
      "note":        "optional note"
    }

  Day summary (stored inside activities.json under the date key):
    {
      "closed":       bool,
      "total_minutes": int,
      "total_points":  int,
      "sessions":     [ ...activity sessions... ]
    }
"""

import json
import uuid
from datetime import datetime, date
from pathlib import Path
from config import (
    AAR_LOG_PATH, LEARN_LOG_PATH, DATA_DIR,
    PROGRESS_CODES,
    BONUS_6H_PRODUCTIVE, BONUS_8H_PRODUCTIVE,
)

ACTIVITIES_PATH = DATA_DIR / "activities.json"

# ── Helpers ────────────────────────────────────────────────────────────────

def _today() -> str:
    """Return today's date as YYYY-MM-DD string."""
    return date.today().isoformat()


def _load(path: Path) -> dict:
    """Load a JSON file, return empty dict if missing or corrupt."""
    try:
        if path.exists():
            with open(path, "r", encoding="utf-8") as f:
                return json.load(f)
    except (json.JSONDecodeError, OSError):
        pass
    return {}


def _save(path: Path, data: dict):
    """Write data to a JSON file with readable formatting."""
    with open(path, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2, ensure_ascii=False)


# ── Activities ─────────────────────────────────────────────────────────────

def get_day(date_str: str = None) -> dict:
    """
    Return the day record for a given date (default today).
    Creates a fresh record if none exists yet.
    """
    date_str = date_str or _today()
    data = _load(ACTIVITIES_PATH)
    if date_str not in data:
        return {
            "closed": False,
            "total_minutes": 0,
            "total_points": 0,
            "sessions": [],
        }
    return data[date_str]


def get_today() -> dict:
    return get_day(_today())


def save_day(day: dict, date_str: str = None):
    """Write a day record back to disk."""
    date_str = date_str or _today()
    data = _load(ACTIVITIES_PATH)
    data[date_str] = day
    _save(ACTIVITIES_PATH, data)


def add_session(session: dict) -> dict:
    """
    Append a completed activity session to today's record.
    Recalculates totals automatically.
    Returns the updated day record.
    """
    day = get_today()

    if day.get("closed"):
        raise ValueError("Today is already closed. Cannot add sessions.")

    # Assign unique id if missing
    if "id" not in session:
        session["id"] = str(uuid.uuid4())

    # Ensure date is stamped
    session["date"] = _today()

    day["sessions"].append(session)
    day["total_minutes"] = sum(s["minutes"] for s in day["sessions"])
    day["total_points"]  = _calculate_day_points(day["sessions"])

    save_day(day)
    return day


def close_day() -> dict:
    """
    Mark today as closed and finalize score.
    Returns the closed day record.
    """
    day = get_today()

    if day.get("closed"):
        raise ValueError("Today is already closed.")

    day["closed"] = True
    day["total_points"] = _calculate_day_points(day["sessions"])
    day["closed_at"] = datetime.now().strftime("%H:%M")

    save_day(day)
    return day


def is_today_closed() -> bool:
    return get_today().get("closed", False)


def get_all_days() -> dict:
    """Return the full activities store, all dates."""
    return _load(ACTIVITIES_PATH)


def get_recent_days(n: int = 7) -> list[dict]:
    """
    Return the last n closed days as a list, newest first.
    Each item includes the date string injected as 'date' key.
    """
    data = _load(ACTIVITIES_PATH)
    closed = []
    for date_str, day in data.items():
        if day.get("closed"):
            entry = dict(day)
            entry["date"] = date_str
            closed.append(entry)

    closed.sort(key=lambda d: d["date"], reverse=True)
    return closed[:n]


# ── Scoring ────────────────────────────────────────────────────────────────

# Productive codes that count toward bonuses
_PRODUCTIVE = {"L", "T", "R"}


def _calculate_day_points(sessions: list) -> int:
    """
    Points = sum of (hours * multiplier) for each session.
    Bonuses applied for high productive-hour days.
    """
    total = 0
    productive_minutes = 0

    for s in sessions:
        code       = s.get("code", "X")
        minutes    = s.get("minutes", 0)
        multiplier = PROGRESS_CODES.get(code, ("", "", "", 0))[3]
        hours      = minutes / 60
        total     += int(hours * multiplier * 10)  # *10 so 1h Learning = 100 pts

        if code in _PRODUCTIVE:
            productive_minutes += minutes

    # Bonuses
    productive_hours = productive_minutes / 60
    if productive_hours >= 8:
        total += BONUS_8H_PRODUCTIVE
    elif productive_hours >= 6:
        total += BONUS_6H_PRODUCTIVE

    return total


def score_vs_yesterday(today_pts: int) -> dict:
    """
    Compare today's points against yesterday's closed day.
    Returns dict with keys: yesterday_pts, delta, direction ('up'/'down'/'same')
    """
    recent = get_recent_days(2)
    # recent[0] might be today if closed, recent[1] would be yesterday
    # We want the most recent *closed* day that isn't today
    today_str = _today()
    prev_days = [d for d in recent if d["date"] != today_str]

    if not prev_days:
        return {"yesterday_pts": None, "delta": 0, "direction": "same"}

    yesterday_pts = prev_days[0]["total_points"]
    delta = today_pts - yesterday_pts

    return {
        "yesterday_pts": yesterday_pts,
        "delta": abs(delta),
        "direction": "up" if delta > 0 else ("down" if delta < 0 else "same"),
    }


# ── Learn Log ──────────────────────────────────────────────────────────────

def get_learn_log() -> list:
    """Return lessons list sorted by recurrence descending."""
    data = _load(LEARN_LOG_PATH)
    lessons = data.get("lessons", [])
    lessons.sort(key=lambda x: x.get("recurrence", 1), reverse=True)
    return lessons


def add_or_bump_lesson(text: str, tag: str = "") -> dict:
    """
    Add a new lesson, or if a very similar one exists bump its recurrence.
    Similarity check: exact text match (case-insensitive).
    Returns the lesson entry.
    """
    data = _load(LEARN_LOG_PATH)
    lessons = data.get("lessons", [])

    # Check for existing match
    for lesson in lessons:
        if lesson["text"].strip().lower() == text.strip().lower():
            lesson["recurrence"] = lesson.get("recurrence", 1) + 1
            lesson["last_seen"]  = _today()
            _save(LEARN_LOG_PATH, {"lessons": lessons})
            return lesson

    # New lesson
    new_lesson = {
        "id":         str(uuid.uuid4()),
        "text":       text.strip(),
        "tag":        tag.strip(),
        "recurrence": 1,
        "created":    _today(),
        "last_seen":  _today(),
    }
    lessons.append(new_lesson)
    _save(LEARN_LOG_PATH, {"lessons": lessons})
    return new_lesson


def delete_lesson(lesson_id: str):
    data = _load(LEARN_LOG_PATH)
    lessons = data.get("lessons", [])
    lessons = [l for l in lessons if l["id"] != lesson_id]
    _save(LEARN_LOG_PATH, {"lessons": lessons})


# ── Review Log ─────────────────────────────────────────────────────────────

def save_review(review: dict):
    """
    Save an AAR review for a given date.
    review must contain a 'date' key (YYYY-MM-DD).
    """
    data = _load(AAR_LOG_PATH)
    date_str = review.get("date", _today())
    data[date_str] = review
    _save(AAR_LOG_PATH, data)


def get_review(date_str: str = None) -> dict | None:
    date_str = date_str or _today()
    data = _load(AAR_LOG_PATH)
    return data.get(date_str)


def get_all_reviews() -> dict:
    return _load(AAR_LOG_PATH)