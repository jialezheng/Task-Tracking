"""
ui/end_day_screen.py — End Day screen with slot machine score animation.

Animation sequence:
  Phase 1 (0.0 – 1.5s): Random numbers cycle fast in center, full screen
  Phase 2 (1.5 – 2.0s): Number slows and locks on final score
  Phase 3 (2.0 – 2.5s): Score slides up, content fades in below
"""

import customtkinter as ctk
import random
from datetime import date
from ui.theme import COLOR, FONT, PAD, RADIUS, make_label, make_button, make_card
from core.data_store import get_today, close_day, is_today_closed
from config import PROGRESS_CODES


class EndDayScreen(ctk.CTkFrame):
    def __init__(self, parent, app, **kwargs):
        super().__init__(parent, fg_color=COLOR["bg"], corner_radius=0, **kwargs)
        self.app = app
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Close day and collect data
        try:
            if is_today_closed():
                self._day = get_today()
            else:
                self._day = close_day()
        except Exception as e:
            print(f"[ERROR] close_day: {e}")
            self._day = get_today()

        self._total_pts  = self._day.get("total_points", 0)
        self._sessions   = self._day.get("sessions", [])
        self._total_mins = self._day.get("total_minutes", 0)

        self._build_slot_phase()

    # ══════════════════════════════════════════════════════════════════════
    # PHASE 1 & 2 — Slot machine
    # ══════════════════════════════════════════════════════════════════════

    def _build_slot_phase(self):
        """Full-screen slot machine — only the score visible."""
        self._slot_frame = ctk.CTkFrame(
            self, fg_color=COLOR["bg"], corner_radius=0
        )
        self._slot_frame.place(relx=0, rely=0, relwidth=1, relheight=1)
        self._slot_frame.grid_columnconfigure(0, weight=1)
        self._slot_frame.grid_rowconfigure(0, weight=1)

        center = ctk.CTkFrame(
            self._slot_frame, fg_color=COLOR["transparent"]
        )
        center.grid(row=0, column=0)

        make_label(
            center, "DAY COMPLETE",
            style="small_bold", color=COLOR["text_muted"],
        ).pack(pady=(0, PAD["sm"]))

        date_str = date.today().strftime("%A, %B %d")
        make_label(center, date_str, style="subtitle",
                   color=COLOR["text_secondary"]).pack(pady=(0, PAD["xl"]))

        make_label(
            center, "TODAY'S SCORE",
            style="small_bold", color=COLOR["text_muted"],
        ).pack(pady=(0, PAD["sm"]))

        # The big score number
        self._slot_var = ctk.StringVar(value="0")
        self._slot_label = ctk.CTkLabel(
            center,
            textvariable=self._slot_var,
            font=("Segoe UI", 96, "bold"),
            text_color=COLOR["gold"],
        )
        self._slot_label.pack(pady=(0, PAD["xs"]))

        make_label(
            center, "points",
            style="body_bold", color=COLOR["gold_text"],
        ).pack()

        # Start slot animation
        self._slot_step = 0
        self._slot_total_steps = 20   # phase 1: fast random
        self._slot_slow_steps  = 10   # phase 2: slow to final
        self._run_slot()

    def _run_slot(self):
        """
        Steps 0-44: fast random numbers (every 30ms)
        Steps 45-59: slow down, converging on final score (every 80ms)
        Step 60: lock on final, trigger slide transition
        """
        total = self._slot_total_steps + self._slot_slow_steps

        if self._slot_step < self._slot_total_steps:
            # Phase 1 — pure random
            self._slot_var.set(str(random.randint(0, max(999, self._total_pts * 2))))
            self._slot_step += 1
            self.after(30, self._run_slot)

        elif self._slot_step < total:
            # Phase 2 — converge toward final score
            progress  = (self._slot_step - self._slot_total_steps) / self._slot_slow_steps
            noise     = int((1 - progress) * max(50, self._total_pts * 0.3))
            converged = self._total_pts + random.randint(-noise, noise)
            converged = max(0, converged)
            self._slot_var.set(str(converged))
            self._slot_step += 1
            self.after(80, self._run_slot)

        else:
            # Lock on final score
            self._slot_var.set(str(self._total_pts))
            # Pause 400ms then start slide transition
            self.after(400, self._start_slide_transition)

    # ══════════════════════════════════════════════════════════════════════
    # PHASE 3 — Slide score up, reveal content
    # ══════════════════════════════════════════════════════════════════════

    def _start_slide_transition(self):
        """Destroy slot frame and build the full page with score at top."""
        self._slot_frame.destroy()
        self._build_full_page()

    def _build_full_page(self):
        """Full end day layout — score at top, stats, top tasks, buttons."""
        # Outer scrollable so nothing gets cut on small screens
        scroll = ctk.CTkScrollableFrame(
            self, fg_color=COLOR["bg"], corner_radius=0,
            scrollbar_button_color=COLOR["border"],
            scrollbar_button_hover_color=COLOR["bg_elevated"],
        )
        scroll.place(relx=0, rely=0, relwidth=1, relheight=1)
        scroll.grid_columnconfigure(0, weight=1)

        # ── Header ────────────────────────────────────────────────────────
        make_label(
            scroll, "DAY COMPLETE",
            style="small_bold", color=COLOR["text_muted"],
        ).grid(row=0, column=0, pady=(PAD["lg"], 0))

        date_str = date.today().strftime("%A, %B %d")
        make_label(scroll, date_str, style="title").grid(
            row=1, column=0, pady=(PAD["xs"], PAD["lg"])
        )

        # ── Score (big, gold) ─────────────────────────────────────────────
        score_frame = ctk.CTkFrame(scroll, fg_color=COLOR["transparent"])
        score_frame.grid(row=2, column=0, pady=(0, PAD["lg"]))

        ctk.CTkLabel(
            score_frame,
            text=str(self._total_pts),
            font=("Segoe UI", 96, "bold"),
            text_color=COLOR["gold"],
        ).pack()

        make_label(
            score_frame, "points",
            style="body_bold", color=COLOR["gold_text"],
        ).pack()

        # ── Stats row (horizontal) ────────────────────────────────────────
        h, m       = divmod(self._total_mins, 60)
        time_str   = f"{h}h {m}m" if h else f"{m}m" if m else "0h 0m"
        task_count = len(self._sessions)

        stats_row = ctk.CTkFrame(scroll, fg_color=COLOR["transparent"])
        stats_row.grid(row=3, column=0, pady=(0, PAD["lg"]),
                       padx=PAD["xl"], sticky="ew")
        stats_row.grid_columnconfigure((0, 1), weight=1)

        self._stat_card(stats_row, "⏱", time_str, "Time Tracked",
                        COLOR["primary"], col=0)
        self._stat_card(stats_row, "✓", str(task_count), "Tasks Done",
                        COLOR["success"], col=1)

        # ── Top 5 tasks by points (horizontal) ───────────────────────────
        if self._sessions:
            make_label(
                scroll, "TOP ACTIVITIES",
                style="small_bold", color=COLOR["text_muted"],
            ).grid(row=4, column=0, pady=(0, PAD["sm"]))

            top_sessions = sorted(
                self._sessions,
                key=lambda s: s.get("points", self._session_pts(s)),
                reverse=True,
            )[:5]

            tasks_row = ctk.CTkFrame(scroll, fg_color=COLOR["transparent"])
            tasks_row.grid(row=5, column=0, pady=(0, PAD["lg"]),
                           padx=PAD["md"], sticky="ew")

            for i, s in enumerate(top_sessions):
                tasks_row.grid_columnconfigure(i, weight=1)
                self._task_card(tasks_row, s, col=i,
                                total_cols=len(top_sessions))

        # ── Buttons ───────────────────────────────────────────────────────
        btn_frame = ctk.CTkFrame(scroll, fg_color=COLOR["transparent"])
        btn_frame.grid(row=6, column=0, pady=(0, PAD["xl"]))

        make_button(
            btn_frame, "Go to Review  →",
            command=lambda: self.app.navigate("review"),
            style="primary", width=200, height=50,
        ).grid(row=0, column=0, padx=(0, PAD["md"]))

        make_button(
            btn_frame, "Skip for now",
            command=lambda: self.app.navigate("home"),
            style="ghost", width=140, height=50,
        ).grid(row=0, column=1)

    # ── Helper: stat card ──────────────────────────────────────────────────
    def _stat_card(self, parent, icon: str, value: str,
                   label: str, color: str, col: int):
        card = make_card(parent)
        card.grid(row=0, column=col, sticky="ew",
                  padx=(0 if col == 0 else PAD["sm"], 0))
        card.grid_columnconfigure(0, weight=1)

        ctk.CTkLabel(
            card, text=icon,
            font=("Segoe UI", 26), text_color=color,
        ).grid(row=0, column=0, pady=(PAD["md"], PAD["xs"]))

        make_label(card, value, style="subtitle").grid(row=1, column=0)

        make_label(
            card, label,
            style="small", color=COLOR["text_secondary"],
        ).grid(row=2, column=0, pady=(2, PAD["md"]))

    # ── Helper: task card ──────────────────────────────────────────────────
    def _task_card(self, parent, s: dict, col: int, total_cols: int):
        code       = s.get("code", "L")
        code_data  = PROGRESS_CODES.get(code, ("", "?", COLOR["primary"], 0))
        badge_text  = code_data[1]
        badge_color = code_data[2]
        color       = s.get("color", COLOR["primary"])
        mins        = s.get("minutes", 0)
        sh, sm      = divmod(mins, 60)
        duration    = f"{sh}h {sm}m" if sh else f"{sm}m"
        pts         = self._session_pts(s)

        pad_left = 0 if col == 0 else PAD["sm"]

        card = make_card(parent, elevated=True)
        card.grid(row=0, column=col, sticky="nsew",
                  padx=(pad_left, 0), pady=0)
        card.grid_columnconfigure(0, weight=1)

        # Color accent top bar
        ctk.CTkFrame(
            card, height=4,
            fg_color=color,
            corner_radius=RADIUS["pill"],
        ).grid(row=0, column=0, sticky="ew",
               padx=PAD["sm"], pady=(PAD["sm"], PAD["xs"]))

        # Badge
        ctk.CTkLabel(
            card,
            text=badge_text,
            font=FONT["code_badge"],
            text_color=badge_color,
            fg_color=COLOR["bg_surface"],
            corner_radius=RADIUS["pill"],
            padx=6, pady=2,
        ).grid(row=1, column=0, pady=(0, PAD["xs"]))

        # Task name — truncate if too long
        name = s.get("name", "")
        if len(name) > 16:
            name = name[:14] + "…"
        make_label(card, name, style="small_bold").grid(
            row=2, column=0, padx=PAD["sm"]
        )

        # Duration
        make_label(
            card, duration,
            style="small", color=COLOR["text_secondary"],
        ).grid(row=3, column=0, pady=(2, PAD["xs"]))

        # Points
        ctk.CTkLabel(
            card,
            text=f"+{pts}",
            font=FONT["small_bold"],
            text_color=COLOR["gold"],
        ).grid(row=4, column=0, pady=(0, PAD["sm"]))

    # ── Helper: calculate points for one session ───────────────────────────
    def _session_pts(self, s: dict) -> int:
        code       = s.get("code", "X")
        minutes    = s.get("minutes", 0)
        multiplier = PROGRESS_CODES.get(code, ("", "", "", 0))[3]
        return int((minutes / 60) * multiplier * 10)