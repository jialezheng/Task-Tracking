"""
config.py — App-wide constants, paths, and progress code definitions.
Edit PROGRESS_CODES and POINT_WEIGHTS here to tune scoring.
"""

import os
from pathlib import Path
from dotenv import load_dotenv

load_dotenv()

# ── Paths ──────────────────────────────────────────────────────────────────
BASE_DIR   = Path(__file__).parent
DATA_DIR   = BASE_DIR / "data"
DATA_DIR.mkdir(exist_ok=True)

AAR_LOG_PATH    = DATA_DIR / "review_log.json"
LEARN_LOG_PATH  = DATA_DIR / "learn_log.json"
SETTINGS_PATH   = DATA_DIR / "settings.json"

# ── API Keys ───────────────────────────────────────────────────────────────
ANTHROPIC_API_KEY  = os.getenv("ANTHROPIC_API_KEY", "")
GOOGLE_SHEET_NAME  = os.getenv("GOOGLE_SHEET_NAME", "Time checking sheet")

# ── Google Sheets column layout ────────────────────────────────────────────
# Zero-indexed positions matching your sheet template
COL_DATE         = 0   # MM-DD-YY
COL_WEEK         = 1   # Week # 00-15
COL_ACTIVITY     = 2   # Activity Description
COL_CODE         = 3   # Progress Code
COL_START        = 4   # Start Time
COL_END          = 5   # End Time
COL_HOURS        = 6   # Hours (15-min increments)
COL_DELIVERABLE  = 7   # Deliverables (Hyperlink)

# Each quarter uses a separate sheet tab. Tab names follow this pattern.
# Add new quarters here as needed.
QUARTER_TABS = [
    "Q1 (Jan–Mar)",
    "Q2 (Apr–Jun)",
    "Q3 (Jul–Sep)",
    "Q4 (Oct–Dec)",
]

# ── Progress Codes ─────────────────────────────────────────────────────────
# code -> (display label, color hex, point multiplier per hour)
PROGRESS_CODES = {
    "L":  ("Learning / Study",      "#4A9EFF", 10),   # high value
    "T":  ("Task Completed",        "#50C878", 8),    # productive
    "R":  ("Reflection",            "#B388FF", 7),    # quality time
    "M":  ("Meeting / Class",       "#FFD166", 5),    # moderate
    "P":  ("Planning",              "#FF9F43", 4),    # low-medium
    "X":  ("Unproductive",          "#888888", 0),    # zero points
}

# Fallback color for unknown codes
UNKNOWN_CODE_COLOR = "#AAAAAA"

# ── Scoring ────────────────────────────────────────────────────────────────
# Points = hours * multiplier (from PROGRESS_CODES above)
# Bonus thresholds
BONUS_6H_PRODUCTIVE  = 20   # bonus if 6+ hours of L/T/R in one day
BONUS_8H_PRODUCTIVE  = 40   # bonus if 8+ hours of L/T/R in one day

# ── Timeline ───────────────────────────────────────────────────────────────
TIMELINE_INTERVAL_MINUTES = 10   # grid resolution

# ── App behavior ───────────────────────────────────────────────────────────
AUTO_CLOSE_HOUR   = 0    # midnight auto-close (24h, 0 = 12:00 AM)
AUTO_CLOSE_MINUTE = 0

APP_TITLE   = "STUDY TRACKING"
APP_WIDTH   = 1100
APP_HEIGHT  = 700
MIN_WIDTH   = 900
MIN_HEIGHT  = 600

# ── Scoring ────────────────────────────────────────────────────────────────
BONUS_6H_PRODUCTIVE  = 200
BONUS_8H_PRODUCTIVE  = 400