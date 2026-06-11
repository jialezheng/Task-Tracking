# STUDY TRACKING

A personal daily study tracker with game-like UI, Google Sheets integration, and AI-powered review.

---

## Stack
- **Python 3.11+**
- **CustomTkinter** — modern dark UI
- **gspread** — Google Sheets read
- **Anthropic Python SDK** — AI advisor
- **python-dotenv** — secrets management

---

## Setup

### 1. Clone & install dependencies
```bash
git clone https://github.com/YOUR_USERNAME/study-tracking.git
cd study-tracking
pip install -r requirements.txt
```

### 2. Configure environment
```bash
cp .env.example .env
# Edit .env and fill in your API keys (see Step 2 and Step 7 of build guide)
```

### 3. Run
```bash
python main.py
```

---

## Build Roadmap

| Step | Module | Status |
|------|--------|--------|
| 1 | Theme, App shell, Screen router | ✅ Done |
| 2 | `sheets_reader.py` — Google Sheets OAuth + parser | 🔜 Next |
| 3 | `home_screen.py` — Timeline visualization | ⬜ |
| 4 | `point_engine.py` + `end_day_screen.py` | ⬜ |
| 5 | `review_screen.py` + `review_store.py` | ⬜ |
| 6 | `learn_log.py` + `learn_log_screen.py` | ⬜ |
| 7 | `ai_advisor.py` — Claude API integration | ⬜ |
| 8 | Weekly / Monthly summary views | ⬜ |

---

## Project Structure
```
study_tracking/
├── main.py
├── config.py
├── requirements.txt
├── .env                  ← gitignored, you create this
├── .env.example
├── .gitignore
│
├── core/
│   ├── sheets_reader.py  (Step 2)
│   ├── point_engine.py   (Step 4)
│   ├── review_store.py   (Step 5)
│   ├── learn_log.py      (Step 6)
│   └── ai_advisor.py     (Step 7)
│
├── ui/
│   ├── app.py            ← screen router
│   ├── theme.py          ← all colors, fonts, widget factories
│   ├── home_screen.py
│   ├── end_day_screen.py
│   ├── review_screen.py
│   └── learn_log_screen.py
│
└── data/                 ← gitignored JSON storage
    ├── review_log.json
    ├── learn_log.json
    └── settings.json
```

---

## Google Sheets Format
Your sheet should have these columns (in order):

| Date (MM-DD-YY) | Week # | Activity Description | Progress Code | Start Time | End Time | Hours | Deliverables |

Each 3-month quarter uses a separate tab within the same Google Sheets file.

### Progress Codes
| Code | Meaning | Points/hr |
|------|---------|-----------|
| L | Learning / Study | 10 |
| T | Task Completed | 8 |
| R | Reflection | 7 |
| M | Meeting / Class | 5 |
| P | Planning | 4 |
| X | Unproductive | 0 |
