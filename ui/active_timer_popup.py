"""
ui/active_timer_popup.py — Centered popup showing live timer for active session.
"""

import customtkinter as ctk
from ui.theme import COLOR, FONT, PAD, RADIUS, make_label, make_button, make_card
from core.activity_timer import ActivityTimer
from config import PROGRESS_CODES

# Darker gold for elapsed time — distinct from header clock
TIMER_COLOR = "#D4840A"


class ActiveTimerPopup(ctk.CTkToplevel):
    def __init__(self, parent, timer: ActivityTimer,
                 session_info: dict, on_end: callable):
        super().__init__(parent)
        self._timer    = timer
        self._session  = session_info
        self._on_end   = on_end
        self._ticking  = True

        color  = session_info.get("color", COLOR["primary"])
        code   = session_info.get("code", "L")
        name   = session_info.get("name", "Activity")

        # Get symbol from PROGRESS_CODES
        code_data = PROGRESS_CODES.get(code, ("", "●", color, 0))
        symbol    = code_data[1]

        self.title(f"Tracking — {name}")
        self.geometry("380x440")
        self.resizable(False, False)
        self.configure(fg_color=COLOR["bg"])

        # Center on screen
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"+{sw // 2 - 190}+{sh // 2 - 220}")

        self.protocol("WM_DELETE_WINDOW", self.withdraw)
        self._build(name, code, symbol, color)
        self._tick()

    def _build(self, name: str, code: str, symbol: str, color: str):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        card = make_card(self, elevated=True)
        card.grid(row=0, column=0, sticky="nsew",
                  padx=PAD["lg"], pady=PAD["lg"])
        card.grid_columnconfigure(0, weight=1)

        # Color accent bar at top
        ctk.CTkFrame(
            card, height=6,
            fg_color=color,
            corner_radius=RADIUS["pill"],
        ).grid(row=0, column=0, sticky="ew",
               padx=PAD["md"], pady=(PAD["md"], PAD["lg"]))

        # Type badge — fixed type color, short word
        code_data  = PROGRESS_CODES.get(code, ("", "?", "#9D6FF0", 0))
        badge_text  = code_data[1]
        badge_color = code_data[2]

        ctk.CTkLabel(
            card,
            text=badge_text,
            font=FONT["code_badge"],
            text_color=badge_color,
            fg_color=COLOR["bg_elevated"],
            corner_radius=RADIUS["pill"],
            padx=10, pady=4,
        ).grid(row=1, column=0, pady=(0, PAD["xs"]))

        # Task name
        make_label(card, name, style="subtitle").grid(
            row=2, column=0, pady=(0, PAD["lg"])
        )

        # Big elapsed timer — darker gold
        self._elapsed_label = ctk.CTkLabel(
            card,
            text="0:00:00",
            font=FONT["points"],
            text_color=TIMER_COLOR,
        )
        self._elapsed_label.grid(row=3, column=0, pady=(0, PAD["xl"]))

        # Break / Resume
        self._break_btn = make_button(
            card, "⏸   Take a Break",
            command=self._toggle_break,
            style="secondary",
            height=48, width=260,
        )
        self._break_btn.grid(row=4, column=0, pady=(0, PAD["sm"]))

        # End session
        make_button(
            card, "■   End Session",
            command=self._end_session,
            style="danger",
            height=48, width=260,
        ).grid(row=5, column=0, pady=(0, PAD["md"]))

        make_label(
            card,
            "You can close this window — tracking continues.",
            style="small", color=COLOR["text_muted"],
        ).grid(row=6, column=0, pady=(0, PAD["md"]))

    def _tick(self):
        if not self._ticking:
            return
        h, m, s = self._timer.get_elapsed()
        self._elapsed_label.configure(text=f"{h}:{m:02d}:{s:02d}")
        self.after(1000, self._tick)

    def _toggle_break(self):
        if self._timer.is_paused:
            self._timer.resume()
            self._break_btn.configure(text="⏸   Take a Break")
        else:
            self._timer.pause()
            self._break_btn.configure(text="▶   Resume")

    def _end_session(self):
        self._ticking = False
        self.destroy()
        self._on_end()

    def show(self):
        self.deiconify()
        self.focus()