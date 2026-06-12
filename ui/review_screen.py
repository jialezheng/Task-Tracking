"""
ui/review_screen.py — Daily Review screen (AAR format).
Focuses on today's closed day. Shows brief summary of recent past days.
"""

import customtkinter as ctk
from datetime import date, datetime
from ui.theme import COLOR, FONT, PAD, RADIUS, make_label, make_button, make_card
from core.data_store import (
    get_today, get_recent_days, get_review, save_review,
    add_or_bump_lesson, is_today_closed
)


class ReviewScreen(ctk.CTkFrame):
    def __init__(self, parent, app, **kwargs):
        super().__init__(parent, fg_color=COLOR["bg"], corner_radius=0, **kwargs)
        self.app = app
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)
        self._build()

    def _build(self):
        # Main horizontal split: left = today review, right = past summary
        self._pane = ctk.CTkFrame(self, fg_color=COLOR["bg"], corner_radius=0)
        self._pane.grid(row=0, column=0, sticky="nsew",
                        padx=PAD["lg"], pady=PAD["lg"])
        self._pane.grid_columnconfigure(0, weight=3)  # review side wider
        self._pane.grid_columnconfigure(1, weight=1)  # summary side narrower
        self._pane.grid_rowconfigure(0, weight=1)

        self._build_review_side()
        self._build_summary_side()

    # ══════════════════════════════════════════════════════════════════════
    # LEFT — Today's review
    # ══════════════════════════════════════════════════════════════════════

    def _build_review_side(self):
        scroll = ctk.CTkScrollableFrame(
            self._pane, fg_color=COLOR["bg"], corner_radius=0,
            scrollbar_button_color=COLOR["border"],
            scrollbar_button_hover_color=COLOR["bg_elevated"],
        )
        scroll.grid(row=0, column=0, sticky="nsew", padx=(0, PAD["md"]))
        scroll.grid_columnconfigure(0, weight=1)

        today_closed = is_today_closed()
        today_str    = date.today().isoformat()
        existing     = get_review(today_str) or {}

        # ── Header ────────────────────────────────────────────────────────
        header = ctk.CTkFrame(scroll, fg_color=COLOR["transparent"])
        header.grid(row=0, column=0, sticky="ew", pady=(0, PAD["lg"]))
        header.grid_columnconfigure(0, weight=1)

        make_label(header, "DAILY REVIEW", style="small_bold",
                   color=COLOR["text_muted"]).grid(row=0, column=0, sticky="w")
        make_label(
            header,
            date.today().strftime("%A, %B %d"),
            style="title",
        ).grid(row=1, column=0, sticky="w")

        # Status chip
        if today_closed:
            chip_text  = "Day Closed"
            chip_color = COLOR["success"]
            chip_bg    = COLOR["success_light"]
        else:
            chip_text  = "Day Still Open"
            chip_color = COLOR["gold"]
            chip_bg    = COLOR["gold_light"]

        chip = ctk.CTkFrame(header, fg_color=chip_bg,
                            corner_radius=RADIUS["pill"])
        chip.grid(row=0, column=1, rowspan=2, sticky="e")
        ctk.CTkLabel(
            chip, text=chip_text,
            font=FONT["small_bold"],
            text_color=chip_color,
            padx=12, pady=4,
        ).pack()

        # ── Not closed warning ────────────────────────────────────────────
        if not today_closed:
            warn = make_card(scroll, elevated=False)
            warn.configure(border_color=COLOR["gold"],
                           fg_color=COLOR["gold_light"])
            warn.grid(row=1, column=0, sticky="ew", pady=(0, PAD["md"]))
            warn.grid_columnconfigure(0, weight=1)
            make_label(
                warn,
                "Close today first via  END DAY ▶  on the Today page.",
                style="body", color=COLOR["gold_text"],
            ).grid(padx=PAD["md"], pady=PAD["md"])

        row = 2

        # ── Today's stats snapshot ────────────────────────────────────────
        day      = get_today()
        sessions = day.get("sessions", [])
        mins     = day.get("total_minutes", 0)
        pts      = day.get("total_points", 0)
        h, m     = divmod(mins, 60)
        time_str = f"{h}h {m}m" if h else f"{m}m" if m else "0h 0m"

        snap = make_card(scroll)
        snap.grid(row=row, column=0, sticky="ew", pady=(0, PAD["md"]))
        snap.grid_columnconfigure((0, 1, 2), weight=1)
        row += 1

        for i, (icon, val, lbl, clr) in enumerate([
            ("⏱", time_str,          "Time Tracked", COLOR["primary"]),
            ("✓", str(len(sessions)), "Tasks Done",   COLOR["success"]),
            ("⭐", f"{pts} pts",      "Score",        COLOR["gold"]),
        ]):
            ctk.CTkLabel(snap, text=icon,
                         font=("Segoe UI", 22),
                         text_color=clr).grid(
                row=0, column=i, pady=(PAD["md"], PAD["xs"])
            )
            make_label(snap, val, style="subtitle").grid(row=1, column=i)
            make_label(snap, lbl, style="small",
                       color=COLOR["text_secondary"]).grid(
                row=2, column=i, pady=(2, PAD["md"])
            )

        # ── AAR Fields ────────────────────────────────────────────────────
        aar_fields = [
            ("goal",     "🎯  What was your goal / plan for today?",
             "What did you set out to accomplish?"),
            ("went_well", "✅  What went well?",
             "Activities, habits, or wins to keep doing."),
            ("didnt_well", "⚠  What didn't go well?",
             "Blockers, distractions, or things to improve."),
            ("learned",   "💡  What did you learn?",
             "Insights, lessons, or skills picked up today."),
        ]

        self._aar_entries: dict[str, ctk.CTkTextbox] = {}

        for key, title, placeholder in aar_fields:
            make_label(scroll, title, style="body_bold").grid(
                row=row, column=0, sticky="w",
                pady=(0, PAD["xs"])
            )
            row += 1

            box = ctk.CTkTextbox(
                scroll,
                height=90,
                font=FONT["body"],
                fg_color=COLOR["bg_input"],
                border_color=COLOR["border"],
                border_width=1,
                text_color=COLOR["text_primary"],
                corner_radius=RADIUS["md"],
                wrap="word",
            )
            box.grid(row=row, column=0, sticky="ew",
                     pady=(0, PAD["md"]))
            row += 1

            # Pre-fill if review exists
            saved_text = existing.get(key, "")
            if saved_text:
                box.insert("1.0", saved_text)

            self._aar_entries[key] = box

        # ── Save to Learn Log button (for "learned" field) ────────────────
        learn_hint = ctk.CTkFrame(scroll, fg_color=COLOR["transparent"])
        learn_hint.grid(row=row, column=0, sticky="ew",
                        pady=(0, PAD["md"]))
        learn_hint.grid_columnconfigure(0, weight=1)
        row += 1

        make_label(
            learn_hint,
            "Tap below to save your lesson directly to the Learn Log.",
            style="small", color=COLOR["text_muted"],
        ).grid(row=0, column=0, sticky="w")

        make_button(
            learn_hint, "✦  Save Lesson to Learn Log",
            command=self._save_lesson,
            style="secondary", height=38,
        ).grid(row=1, column=0, sticky="w", pady=(PAD["xs"], 0))

        # ── Save review button ────────────────────────────────────────────
        self._save_status = ctk.StringVar(value="")
        make_button(
            scroll, "Save Review",
            command=self._save_review,
            style="primary", height=48,
        ).grid(row=row, column=0, sticky="ew", pady=(PAD["sm"], PAD["xs"]))
        row += 1

        ctk.CTkLabel(
            scroll,
            textvariable=self._save_status,
            font=FONT["small"],
            text_color=COLOR["success"],
        ).grid(row=row, column=0, pady=(0, PAD["lg"]))

    # ══════════════════════════════════════════════════════════════════════
    # RIGHT — Past days summary
    # ══════════════════════════════════════════════════════════════════════

    def _build_summary_side(self):
        right = ctk.CTkScrollableFrame(
            self._pane, fg_color=COLOR["bg"], corner_radius=0,
            scrollbar_button_color=COLOR["border"],
            scrollbar_button_hover_color=COLOR["bg_elevated"],
        )
        right.grid(row=0, column=1, sticky="nsew")
        right.grid_columnconfigure(0, weight=1)

        make_label(right, "RECENT DAYS", style="small_bold",
                   color=COLOR["text_muted"]).grid(
            row=0, column=0, sticky="w", pady=(0, PAD["sm"])
        )

        recent = get_recent_days(7)
        today_str = date.today().isoformat()

        # Filter out today
        past = [d for d in recent if d["date"] != today_str]

        if not past:
            empty = make_card(right)
            empty.grid(row=1, column=0, sticky="ew")
            empty.grid_columnconfigure(0, weight=1)
            make_label(
                empty, "No past days yet.",
                style="small", color=COLOR["text_muted"],
            ).grid(padx=PAD["md"], pady=PAD["lg"])
            return

        for i, d in enumerate(past):
            self._build_past_day_card(right, d, i + 1)

    def _build_past_day_card(self, parent, d: dict, row: int):
        from config import PROGRESS_CODES

        date_str  = d["date"]
        pts       = d.get("total_points", 0)
        mins      = d.get("total_minutes", 0)
        sessions  = d.get("sessions", [])
        h, m_val  = divmod(mins, 60)
        time_str  = f"{h}h {m_val}m" if h else f"{m_val}m" if m_val else "0h"

        # Parse date for display
        try:
            dt       = datetime.strptime(date_str, "%Y-%m-%d")
            day_name = dt.strftime("%a, %b %d")
        except Exception:
            day_name = date_str

        card = make_card(parent)
        card.grid(row=row, column=0, sticky="ew", pady=(0, PAD["xs"]))
        card.grid_columnconfigure(0, weight=1)

        # Date + score
        top = ctk.CTkFrame(card, fg_color=COLOR["transparent"])
        top.grid(row=0, column=0, sticky="ew",
                 padx=PAD["md"], pady=(PAD["sm"], PAD["xs"]))
        top.grid_columnconfigure(0, weight=1)

        make_label(top, day_name, style="small_bold").grid(
            row=0, column=0, sticky="w"
        )
        ctk.CTkLabel(
            top,
            text=f"⭐ {pts}",
            font=FONT["small_bold"],
            text_color=COLOR["gold"],
        ).grid(row=0, column=1, sticky="e")

        # Time + tasks
        make_label(
            card,
            f"{time_str}  ·  {len(sessions)} tasks",
            style="small", color=COLOR["text_muted"],
        ).grid(row=1, column=0, sticky="w",
               padx=PAD["md"], pady=(0, PAD["sm"]))

        # Mini activity color dots
        if sessions:
            dots = ctk.CTkFrame(card, fg_color=COLOR["transparent"])
            dots.grid(row=2, column=0, sticky="w",
                      padx=PAD["md"], pady=(0, PAD["sm"]))
            for j, s in enumerate(sessions[:8]):
                ctk.CTkFrame(
                    dots,
                    width=8, height=8,
                    fg_color=s.get("color", COLOR["primary"]),
                    corner_radius=RADIUS["pill"],
                ).grid(row=0, column=j, padx=(0, 3))

    # ══════════════════════════════════════════════════════════════════════
    # Actions
    # ══════════════════════════════════════════════════════════════════════

    def _save_review(self):
        today_str = date.today().isoformat()
        review = {
            "date":       today_str,
            "goal":       self._aar_entries["goal"].get("1.0", "end-1c").strip(),
            "went_well":  self._aar_entries["went_well"].get("1.0", "end-1c").strip(),
            "didnt_well": self._aar_entries["didnt_well"].get("1.0", "end-1c").strip(),
            "learned":    self._aar_entries["learned"].get("1.0", "end-1c").strip(),
            "saved_at":   datetime.now().strftime("%H:%M"),
        }
        try:
            save_review(review)
            self._save_status.set("✓  Review saved successfully")
            self.after(3000, lambda: self._save_status.set(""))
        except Exception as e:
            self._save_status.set(f"Error: {e}")

    def _save_lesson(self):
        """Take text from the 'learned' field and push to Learn Log."""
        text = self._aar_entries["learned"].get("1.0", "end-1c").strip()
        if not text:
            self._save_status.set("⚠  Write something in the 'What did you learn' field first.")
            self.after(3000, lambda: self._save_status.set(""))
            return
        try:
            add_or_bump_lesson(text)
            self._save_status.set("✦  Lesson saved to Learn Log")
            self.after(3000, lambda: self._save_status.set(""))
        except Exception as e:
            self._save_status.set(f"Error: {e}")