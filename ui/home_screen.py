"""
ui/home_screen.py — Today's view. Stat cards above timeline.
Activities list has three-dot edit menu.
"""

import customtkinter as ctk
from datetime import datetime
from ui.theme import COLOR, FONT, PAD, RADIUS, make_label, make_button, make_card
from core.activity_timer import ActivityTimer
from core.data_store import get_today, add_session, save_day


class HomeScreen(ctk.CTkFrame):
    def __init__(self, parent, app, **kwargs):
        super().__init__(parent, fg_color=COLOR["bg"], corner_radius=0, **kwargs)
        self.app = app
        self._timer: ActivityTimer | None = None
        self._active_session_info: dict | None = None
        self._timer_bar   = None
        self._timer_popup = None

        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)
        self._build()
        self._tick_clock()
        self._refresh_stats()

    def _build(self):
        # ── Header ────────────────────────────────────────────────────────
        header = ctk.CTkFrame(self, fg_color=COLOR["transparent"],
                              corner_radius=0)
        header.grid(row=0, column=0, sticky="ew",
                    padx=PAD["lg"], pady=(PAD["lg"], PAD["sm"]))
        header.grid_columnconfigure(1, weight=1)

        make_label(
            header,
            datetime.now().strftime("%A, %B %d"),
            style="title",
        ).grid(row=0, column=0, sticky="w")

        self._time_label = ctk.CTkLabel(
            header,
            text=datetime.now().strftime("%I:%M:%S %p"),
            font=FONT["title"],
            text_color=COLOR["gold_text"],
        )
        self._time_label.grid(row=0, column=2, sticky="e")

        # ── Scrollable content ────────────────────────────────────────────
        self._scroll = ctk.CTkScrollableFrame(
            self, fg_color=COLOR["bg"], corner_radius=0,
            scrollbar_button_color=COLOR["border"],
            scrollbar_button_hover_color=COLOR["bg_elevated"],
        )
        self._scroll.grid(row=1, column=0, sticky="nsew",
                          padx=PAD["lg"], pady=0)
        self._scroll.grid_columnconfigure(0, weight=1)

        # Order: stat cards → timeline → session list
        self._build_stats()
        self._build_timeline()
        self._build_session_list()

        # ── Bottom bar ────────────────────────────────────────────────────
        self._bottom = ctk.CTkFrame(
            self, fg_color=COLOR["bg_surface"], corner_radius=0,
            border_width=1, border_color=COLOR["border"],
        )
        self._bottom.grid(row=2, column=0, sticky="ew")
        self._bottom.grid_columnconfigure(1, weight=1)

        self._start_btn = make_button(
            self._bottom, "＋  START ACTIVITY",
            command=self._start_activity,
            style="primary", width=190, height=46,
        )
        self._start_btn.grid(row=0, column=0,
                             padx=PAD["lg"], pady=PAD["md"])

        make_button(
            self._bottom, "END DAY  ▶",
            command=self._end_day,
            style="secondary", width=160, height=46,
        ).grid(row=0, column=2, padx=PAD["lg"], pady=PAD["md"])

    # ── Stat cards (row 0) ────────────────────────────────────────────────
    def _build_stats(self):
        stats_row = ctk.CTkFrame(self._scroll, fg_color=COLOR["transparent"])
        stats_row.grid(row=0, column=0, sticky="ew", pady=(0, PAD["md"]))
        stats_row.grid_columnconfigure((0, 1, 2), weight=1)

        self._stat_labels = {}
        stats = [
            ("time",  "0h 0m", "Time Tracked", "⏱", COLOR["primary"]),
            ("tasks", "0",     "Tasks Done",   "✓",  COLOR["success"]),
            ("score", "0 pts", "Score",        "⭐", COLOR["gold"]),
        ]
        for i, (key, val, lbl, icon, clr) in enumerate(stats):
            card = make_card(stats_row)
            card.grid(row=0, column=i, sticky="ew",
                      padx=(PAD["sm"] if i > 0 else 0, 0))
            card.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(card, text=icon,
                         font=("Segoe UI", 26),
                         text_color=clr).grid(
                row=0, column=0, pady=(PAD["md"], PAD["xs"])
            )
            val_lbl = make_label(card, val, style="subtitle")
            val_lbl.grid(row=1, column=0)
            make_label(card, lbl, style="small",
                       color=COLOR["text_secondary"]).grid(
                row=2, column=0, pady=(2, PAD["md"])
            )
            self._stat_labels[key] = val_lbl

    # ── Timeline (row 1) ──────────────────────────────────────────────────
    def _build_timeline(self):
        tl_card = make_card(self._scroll)
        tl_card.grid(row=1, column=0, sticky="ew", pady=(0, PAD["md"]))
        tl_card.grid_columnconfigure(0, weight=1)

        make_label(tl_card, "TODAY'S TIMELINE",
                   style="small_bold",
                   color=COLOR["text_secondary"]).grid(
            row=0, column=0, sticky="w",
            padx=PAD["md"], pady=(PAD["md"], PAD["sm"])
        )

        self._tl_canvas = ctk.CTkCanvas(
            tl_card, height=60,
            bg=COLOR["bg_elevated"],
            highlightthickness=0,
        )
        self._tl_canvas.grid(row=1, column=0, sticky="ew",
                              padx=PAD["md"], pady=(0, PAD["xs"]))

        ctk.CTkLabel(
            self._tl_canvas,
            text="Activity blocks appear here once you start tracking",
            font=FONT["body"], text_color=COLOR["text_secondary"],
            fg_color=COLOR["transparent"],
        ).place(relx=0.5, rely=0.5, anchor="center")

        time_row = ctk.CTkFrame(tl_card, fg_color=COLOR["transparent"])
        time_row.grid(row=2, column=0, sticky="ew",
                      padx=PAD["md"], pady=(PAD["xs"], PAD["md"]))
        time_row.grid_columnconfigure(1, weight=1)
        make_label(time_row, "12:00 AM", style="small",
                   color=COLOR["text_secondary"]).grid(row=0, column=0)
        make_label(time_row, "11:59 PM", style="small",
                   color=COLOR["text_secondary"]).grid(row=0, column=2)

    # ── Session list (row 2) ──────────────────────────────────────────────
    def _build_session_list(self):
        self._session_container = ctk.CTkFrame(
            self._scroll, fg_color=COLOR["transparent"]
        )
        self._session_container.grid(row=2, column=0, sticky="ew")
        self._session_container.grid_columnconfigure(0, weight=1)
        self._refresh_session_list()

    def _refresh_session_list(self):
        for w in self._session_container.winfo_children():
            w.destroy()

        sessions = get_today().get("sessions", [])

        if not sessions:
            empty = make_card(self._session_container)
            empty.grid(row=0, column=0, sticky="ew", pady=(0, PAD["md"]))
            empty.grid_columnconfigure(0, weight=1)
            ctk.CTkLabel(empty, text="⚡",
                         font=("Segoe UI", 38),
                         text_color=COLOR["gold"]).grid(
                row=0, column=0, pady=(PAD["xl"], PAD["sm"])
            )
            make_label(empty, "No activities yet",
                       style="subtitle").grid(row=1, column=0)
            make_label(
                empty,
                "Press  START ACTIVITY  below to begin tracking.",
                style="body", color=COLOR["text_secondary"],
            ).grid(row=2, column=0, pady=(PAD["xs"], PAD["xl"]))
            return

        make_label(self._session_container, "TODAY'S ACTIVITIES",
                   style="small_bold",
                   color=COLOR["text_secondary"]).grid(
            row=0, column=0, sticky="w", pady=(0, PAD["xs"])
        )

        for i, s in enumerate(reversed(sessions)):
            self._build_session_row(i + 1, s)

    def _build_session_row(self, row_idx: int, s: dict):
        from config import PROGRESS_CODES
        color       = s.get("color", COLOR["primary"])
        code        = s.get("code", "L")
        code_data   = PROGRESS_CODES.get(code, ("", "?", "#9D6FF0", 0))
        badge_text  = code_data[1]
        badge_color = code_data[2]

        row_frame = make_card(self._session_container)
        row_frame.grid(row=row_idx, column=0, sticky="ew",
                    pady=(0, PAD["xs"]))
        row_frame.grid_columnconfigure(2, weight=1)

        # User color dot
        ctk.CTkFrame(
            row_frame, width=12, height=12,
            fg_color=color,
            corner_radius=RADIUS["pill"],
        ).grid(row=0, column=0,
            padx=(PAD["md"], PAD["sm"]), pady=PAD["md"])

        # Type badge
        ctk.CTkLabel(
            row_frame,
            text=badge_text,
            font=FONT["code_badge"],
            text_color=badge_color,
            fg_color=COLOR["bg_elevated"],
            corner_radius=RADIUS["pill"],
            padx=8, pady=4,
        ).grid(row=0, column=1, padx=(0, PAD["sm"]))

        # Task name
        make_label(row_frame, s["name"], style="body_bold").grid(
            row=0, column=2, sticky="w"
        )

        # Time range — plain label, no background frame
        time_str = f"{s.get('start', '?')} – {s.get('end', '?')}"
        make_label(
            row_frame, time_str,
            style="small",
            color=COLOR["text_muted"],
        ).grid(row=0, column=3, padx=(PAD["xs"], PAD["sm"]))

        # Duration — plain label, no background frame
        mins = s.get("minutes", 0)
        h, m = divmod(mins, 60)
        duration = f"{h}h {m}m" if h else f"{m}m"
        make_label(
            row_frame, duration,
            style="small_bold",
            color=COLOR["text_primary"],
        ).grid(row=0, column=4, padx=(PAD["sm"], 0))


        # Three-dot edit
        ctk.CTkButton(
            row_frame,
            text="⋯",
            width=32, height=32,
            font=("Segoe UI", 18),
            fg_color=COLOR["transparent"],
            hover_color=COLOR["bg_elevated"],
            text_color=COLOR["text_secondary"],
            corner_radius=RADIUS["sm"],
            command=lambda sess=s: self._open_edit(sess),
        ).grid(row=0, column=5, padx=(0, PAD["sm"]))


    # ── Edit popup ────────────────────────────────────────────────────────
    def _open_edit(self, session: dict):
        from ui.edit_activity_popup import EditActivityPopup
        EditActivityPopup(
            self,
            session=session,
            on_save=self._on_session_saved,
            on_delete=self._on_session_deleted,
        )

    def _on_session_saved(self, updated: dict):
        day = get_today()
        sessions = day.get("sessions", [])
        for i, s in enumerate(sessions):
            if s["id"] == updated["id"]:
                sessions[i] = updated
                break
        day["sessions"] = sessions
        day["total_minutes"] = sum(s["minutes"] for s in sessions)
        from core.data_store import _calculate_day_points
        day["total_points"] = _calculate_day_points(sessions)
        save_day(day)
        self._refresh_session_list()
        self._refresh_stats()

    def _on_session_deleted(self, session_id: str):
        try:
            day = get_today()
            sessions = [s for s in day.get("sessions", [])
                        if s["id"] != session_id]
            day["sessions"] = sessions
            day["total_minutes"] = sum(s["minutes"] for s in sessions)
            from core.data_store import _calculate_day_points
            day["total_points"] = _calculate_day_points(sessions)
            save_day(day)
        except Exception as e:
            print(f"[ERROR] _on_session_deleted crashed: {e}")
        finally:
            self._refresh_session_list()
            self._refresh_stats()

    # ── Live updates ──────────────────────────────────────────────────────
    def _tick_clock(self):
        self._time_label.configure(
            text=datetime.now().strftime("%I:%M:%S %p")
        )
        self.after(1000, self._tick_clock)

    def _refresh_stats(self):
        day  = get_today()
        mins = day.get("total_minutes", 0)
        h, m = divmod(mins, 60)
        self._stat_labels["time"].configure(
            text=f"{h}h {m}m" if h else f"{m}m" if m else "0h 0m"
        )
        self._stat_labels["tasks"].configure(
            text=str(len(day.get("sessions", [])))
        )
        self._stat_labels["score"].configure(
            text=f"{day.get('total_points', 0)} pts"
        )
        self.after(10000, self._refresh_stats)

    # ── Actions ───────────────────────────────────────────────────────────
    def _start_activity(self):
        if self._timer and self._timer.is_running:
            self._show_timer_popup()
            return
        from ui.start_activity_popup import StartActivityPopup
        StartActivityPopup(self, on_start=self._on_activity_started)

    def _on_activity_started(self, session_info: dict):
        self._active_session_info = session_info
        self._timer = ActivityTimer()
        self._timer.start()
        self._start_btn.configure(
            text="⏱  In Progress",
            fg_color=COLOR["bg_elevated"],
            text_color=COLOR["primary"],
        )
        from ui.active_timer_bar import ActiveTimerBar
        self._timer_bar = ActiveTimerBar(
            self,
            timer=self._timer,
            session_info=session_info,
            on_end=self._on_activity_ended,
            on_show_popup=self._show_timer_popup,
        )
        self._timer_bar.grid(row=3, column=0, sticky="ew",
                              padx=PAD["lg"], pady=(0, PAD["xs"]))
        self._show_timer_popup()

    def _show_timer_popup(self):
        if self._timer_popup and self._timer_popup.winfo_exists():
            self._timer_popup.show()
        else:
            from ui.active_timer_popup import ActiveTimerPopup
            self._timer_popup = ActiveTimerPopup(
                self,
                timer=self._timer,
                session_info=self._active_session_info,
                on_end=self._on_activity_ended,
            )

    def _on_activity_ended(self):
        try:
            if self._timer is None:
                return

            result = self._timer.stop()
            session = {**self._active_session_info, **result, "note": ""}

            try:
                add_session(session)
            except Exception as e:
                print(f"[ERROR] Failed to save session: {e}")

        except Exception as e:
            print(f"[ERROR] _on_activity_ended crashed: {e}")

        finally:
            # Always clean up UI regardless of save success
            if self._timer_bar:
                try:
                    self._timer_bar.stop_ticking()
                    self._timer_bar.destroy()
                except Exception:
                    pass
                self._timer_bar = None

            if self._timer_popup:
                try:
                    if self._timer_popup.winfo_exists():
                        self._timer_popup.destroy()
                except Exception:
                    pass
                self._timer_popup = None

            self._timer = None
            self._active_session_info = None

            self._start_btn.configure(
                text="＋  START ACTIVITY",
                fg_color=COLOR["primary"],
                text_color=COLOR["text_on_primary"],
            )
            self._refresh_session_list()
            self._refresh_stats()

    def _end_day(self):
        # Block if timer is still running
        if self._timer and self._timer.is_running:
            self._show_warning(
                "Timer still running",
                "Please end your current activity before closing the day."
            )
            return

        # Block if today is already closed
        from core.data_store import is_today_closed
        if is_today_closed():
            self._show_warning(
                "Day already closed",
                "Today has already been closed. Check the Review page."
            )
            return

        # Block if no activities logged
        day = get_today()
        if not day.get("sessions"):
            self._show_warning(
                "No activities logged",
                "Track at least one activity before closing the day."
            )
            return

        self.app.navigate("end_day")


    def _show_warning(self, title: str, message: str):
        """Small centered warning popup."""
        popup = ctk.CTkToplevel(self)
        popup.title(title)
        popup.geometry("360x160")
        popup.resizable(False, False)
        popup.configure(fg_color=COLOR["bg"])
        popup.grab_set()
        popup.focus()

        sw = popup.winfo_screenwidth()
        sh = popup.winfo_screenheight()
        popup.geometry(f"+{sw // 2 - 180}+{sh // 2 - 80}")

        popup.grid_columnconfigure(0, weight=1)
        popup.grid_rowconfigure(0, weight=1)

        inner = ctk.CTkFrame(popup, fg_color=COLOR["transparent"])
        inner.grid(row=0, column=0, padx=PAD["lg"], pady=PAD["lg"])

        ctk.CTkLabel(
            inner, text="⚠",
            font=("Segoe UI", 28),
            text_color=COLOR["gold"],
        ).pack(pady=(0, PAD["xs"]))

        make_label(inner, message, style="body",
                color=COLOR["text_secondary"]).pack(pady=(0, PAD["md"]))

        make_button(
            inner, "OK",
            command=popup.destroy,
            style="primary", width=100, height=36,
        ).pack()