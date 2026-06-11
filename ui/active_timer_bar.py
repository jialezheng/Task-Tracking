"""
ui/active_timer_bar.py — Compact bottom bar while session is running.
Click anywhere on it to reopen the full timer popup.
"""

import customtkinter as ctk
from ui.theme import COLOR, FONT, PAD, RADIUS
from core.activity_timer import ActivityTimer


class ActiveTimerBar(ctk.CTkFrame):
    def __init__(self, parent, timer: ActivityTimer,
                 session_info: dict, on_end: callable,
                 on_show_popup: callable, **kwargs):
        super().__init__(
            parent,
            fg_color=COLOR["bg_elevated"],
            corner_radius=RADIUS["md"],
            border_width=1,
            border_color=COLOR["border"],
            **kwargs,
        )
        self._timer        = timer
        self._session      = session_info
        self._on_end       = on_end
        self._on_show_popup = on_show_popup
        self._ticking      = True

        self.grid_columnconfigure(1, weight=1)
        self._build()
        self._tick()

    def _build(self):
        color = self._session.get("color", COLOR["primary"])
        code  = self._session.get("code", "?")

        # Left color dot
        ctk.CTkFrame(
            self, width=12, height=12,
            fg_color=color,
            corner_radius=RADIUS["pill"],
        ).grid(row=0, column=0, padx=(PAD["md"], PAD["sm"]), pady=PAD["sm"])

        # Task name
        ctk.CTkLabel(
            self,
            text=self._session.get("name", "Activity"),
            font=FONT["body_bold"],
            text_color=COLOR["text_primary"],
            anchor="w",
        ).grid(row=0, column=1, sticky="w")

        # Code badge — uses session color
        ctk.CTkLabel(
            self,
            text=code,
            font=FONT["code_badge"],
            text_color=color,
            fg_color=COLOR["bg_surface"],
            corner_radius=RADIUS["sm"],
            padx=6, pady=2,
        ).grid(row=0, column=2, padx=PAD["sm"])

        # Elapsed
        self._elapsed_label = ctk.CTkLabel(
            self,
            text="0:00:00",
            font=FONT["mono"],
            text_color=COLOR["text_secondary"],
        )
        self._elapsed_label.grid(row=0, column=3, padx=PAD["sm"])

        # Open popup button
        ctk.CTkButton(
            self,
            text="↗  Open",
            font=FONT["small_bold"],
            fg_color=COLOR["transparent"],
            hover_color=COLOR["primary_light"],
            text_color=COLOR["primary"],
            corner_radius=RADIUS["md"],
            width=80, height=28,
            command=self._on_show_popup,
        ).grid(row=0, column=4, padx=(0, PAD["sm"]), pady=PAD["sm"])

    def _tick(self):
        if not self._ticking:
            return
        h, m, s = self._timer.get_elapsed()
        self._elapsed_label.configure(text=f"{h}:{m:02d}:{s:02d}")
        self.after(1000, self._tick)

    def stop_ticking(self):
        self._ticking = False