"""
ui/active_timer_popup.py — Centered popup showing live timer for active session.
Can be dismissed and reopened from the bottom bar.
"""

import customtkinter as ctk
from ui.theme import COLOR, FONT, PAD, RADIUS, make_label, make_button, make_card
from core.activity_timer import ActivityTimer


class ActiveTimerPopup(ctk.CTkToplevel):
    def __init__(self, parent, timer: ActivityTimer,
                 session_info: dict, on_end: callable):
        super().__init__(parent)
        self._timer       = timer
        self._session     = session_info
        self._on_end      = on_end
        self._ticking     = True

        color = session_info.get("color", COLOR["primary"])
        code  = session_info.get("code", "?")
        name  = session_info.get("name", "Activity")

        self.title(f"Tracking — {name}")
        self.geometry("380x420")
        self.resizable(False, False)
        self.configure(fg_color=COLOR["bg"])

        # Center on screen
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"+{sw//2 - 190}+{sh//2 - 210}")

        # Don't block — user can dismiss and reopen
        self.protocol("WM_DELETE_WINDOW", self.withdraw)

        self._build(name, code, color)
        self._tick()

    def _build(self, name: str, code: str, color: str):
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(0, weight=1)

        card = make_card(self, elevated=True)
        card.grid(row=0, column=0, sticky="nsew", padx=PAD["lg"], pady=PAD["lg"])
        card.grid_columnconfigure(0, weight=1)

        # Color accent bar at top
        ctk.CTkFrame(
            card, height=6,
            fg_color=color,
            corner_radius=RADIUS["pill"],
        ).grid(row=0, column=0, sticky="ew",
               padx=PAD["md"], pady=(PAD["md"], PAD["lg"]))

        # Code badge — uses session color
        ctk.CTkLabel(
            card,
            text=code,
            font=FONT["code_badge"],
            text_color=color,
            fg_color=COLOR["bg_elevated"],
            corner_radius=RADIUS["sm"],
            padx=10, pady=4,
        ).grid(row=1, column=0, pady=(0, PAD["xs"]))

        # Task name
        make_label(card, name, style="subtitle").grid(
            row=2, column=0, pady=(0, PAD["lg"])
        )

        # Big elapsed timer
        self._elapsed_label = ctk.CTkLabel(
            card,
            text="0:00:00",
            font=FONT["points"],
            text_color=color,
        )
        self._elapsed_label.grid(row=3, column=0, pady=(0, PAD["xl"]))

        # Break / Resume button
        self._break_btn = make_button(
            card, "⏸   Take a Break",
            command=self._toggle_break,
            style="secondary",
            height=48, width=260,
        )
        self._break_btn.grid(row=4, column=0, pady=(0, PAD["sm"]))

        # End session button
        make_button(
            card, "■   End Session",
            command=self._end_session,
            style="danger",
            height=48, width=260,
        ).grid(row=5, column=0, pady=(0, PAD["md"]))

        # Dismiss hint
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
        """Reopen if dismissed."""
        self.deiconify()
        self.focus()