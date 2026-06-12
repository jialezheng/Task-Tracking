"""
ui/edit_activity_popup.py — Edit or delete an existing activity session.
Time spinners increment in 10-minute steps.
"""

import customtkinter as ctk
from ui.theme import COLOR, FONT, PAD, RADIUS, make_label, make_button
from config import PROGRESS_CODES

PRESET_COLORS = [
    "#9D6FF0", "#22C55E", "#38BDF8", "#F59E0B",
    "#FF6B35", "#F472B6", "#FB7185", "#34D399",
]


class EditActivityPopup(ctk.CTkToplevel):
    def __init__(self, parent, session: dict,
                 on_save: callable, on_delete: callable):
        """
        session   — the activity dict to edit (contains id, name, code, color,
                    start, end, minutes)
        on_save   — called with updated session dict
        on_delete — called with session id to remove
        """
        super().__init__(parent)
        self._session   = dict(session)  # work on a copy
        self._on_save   = on_save
        self._on_delete = on_delete
        self._selected_color = session.get("color", PRESET_COLORS[0])
        self._selected_code  = session.get("code", "L")

        self.title("Edit Activity")
        self.geometry("460x620")
        self.resizable(False, False)
        self.configure(fg_color=COLOR["bg"])
        self.grab_set()
        self.focus()

        # Center on screen
        self.update_idletasks()
        sw = self.winfo_screenwidth()
        sh = self.winfo_screenheight()
        self.geometry(f"+{sw // 2 - 230}+{sh // 2 - 310}")

        self._build()

    def _build(self):
        scroll = ctk.CTkScrollableFrame(
            self, fg_color=COLOR["bg"], corner_radius=0,
            scrollbar_button_color=COLOR["border"],
        )
        scroll.pack(fill="both", expand=True, padx=PAD["lg"], pady=PAD["lg"])
        scroll.grid_columnconfigure(0, weight=1)
        row = 0

        # ── Title ──────────────────────────────────────────────────────────
        make_label(scroll, "Edit Activity", style="subtitle").grid(
            row=row, column=0, sticky="w", pady=(0, PAD["md"])
        )
        row += 1

        # ── Task name ──────────────────────────────────────────────────────
        make_label(scroll, "TASK NAME", style="small_bold",
                   color=COLOR["text_muted"]).grid(
            row=row, column=0, sticky="w", pady=(0, PAD["xs"])
        )
        row += 1

        self._name_var = ctk.StringVar(value=self._session.get("name", ""))
        ctk.CTkEntry(
            scroll,
            textvariable=self._name_var,
            font=FONT["body"],
            fg_color=COLOR["bg_input"],
            border_color=COLOR["border"],
            border_width=1,
            text_color=COLOR["text_primary"],
            corner_radius=RADIUS["md"],
            height=42,
        ).grid(row=row, column=0, sticky="ew", pady=(0, PAD["md"]))
        row += 1

        # ── Activity type ──────────────────────────────────────────────────
        make_label(scroll, "ACTIVITY TYPE", style="small_bold",
                   color=COLOR["text_muted"]).grid(
            row=row, column=0, sticky="w", pady=(0, PAD["xs"])
        )
        row += 1

        code_frame = ctk.CTkFrame(scroll, fg_color=COLOR["transparent"])
        code_frame.grid(row=row, column=0, sticky="ew", pady=(0, PAD["md"]))
        row += 1

        self._code_buttons: dict[str, ctk.CTkButton] = {}
        for i, (code, (label, symbol, clr, _)) in enumerate(PROGRESS_CODES.items()):
            btn = ctk.CTkButton(
                code_frame,
                text=label,
                font=FONT["small_bold"],
                fg_color=COLOR["bg_elevated"],
                hover_color=COLOR["primary_light"],
                text_color=COLOR["text_primary"],
                corner_radius=RADIUS["md"],
                height=40,
                command=lambda c=code: self._select_code(c),
            )
            btn.grid(row=0, column=i, padx=(0, PAD["xs"]), sticky="ew")
            code_frame.grid_columnconfigure(i, weight=1)
            self._code_buttons[code] = btn

        self._select_code(self._selected_code)

        # ── Color picker ───────────────────────────────────────────────────
        make_label(scroll, "COLOR", style="small_bold",
                   color=COLOR["text_muted"]).grid(
            row=row, column=0, sticky="w", pady=(0, PAD["xs"])
        )
        row += 1

        color_row = ctk.CTkFrame(scroll, fg_color=COLOR["transparent"])
        color_row.grid(row=row, column=0, sticky="ew", pady=(0, PAD["sm"]))
        row += 1

        self._color_swatches: dict[str, ctk.CTkButton] = {}
        for i, hex_color in enumerate(PRESET_COLORS):
            sw = ctk.CTkButton(
                color_row, text="",
                width=36, height=36,
                fg_color=hex_color,
                hover_color=hex_color,
                corner_radius=RADIUS["md"],
                border_width=3 if hex_color == self._selected_color else 0,
                border_color=COLOR["text_primary"],
                command=lambda c=hex_color: self._select_color(c),
            )
            sw.grid(row=0, column=i, padx=(0, PAD["xs"]))
            self._color_swatches[hex_color] = sw

        self._color_preview = ctk.CTkFrame(
            scroll, height=10,
            fg_color=self._selected_color,
            corner_radius=RADIUS["pill"],
        )
        self._color_preview.grid(row=row, column=0, sticky="ew",
                                 pady=(0, PAD["md"]))
        row += 1

        # ── Time range ─────────────────────────────────────────────────────
        make_label(scroll, "TIME RANGE", style="small_bold",
                   color=COLOR["text_muted"]).grid(
            row=row, column=0, sticky="w", pady=(0, PAD["xs"])
        )
        row += 1

        time_frame = ctk.CTkFrame(scroll, fg_color=COLOR["transparent"])
        time_frame.grid(row=row, column=0, sticky="ew", pady=(0, PAD["md"]))
        row += 1

        start_str = self._session.get("start", "09:00")
        end_str   = self._session.get("end",   "10:00")

        # Parse existing times
        sh, sm = self._parse_time(start_str)
        eh, em = self._parse_time(end_str)

        self._start_h = ctk.IntVar(value=sh)
        self._start_m = ctk.IntVar(value=sm)
        self._end_h   = ctk.IntVar(value=eh)
        self._end_m   = ctk.IntVar(value=em)

        # Start time spinner
        make_label(time_frame, "Start", style="small",
                   color=COLOR["text_secondary"]).grid(
            row=0, column=0, padx=(0, PAD["sm"])
        )
        self._build_spinner(time_frame, self._start_h, 0, 23, row=0, col=1)
        make_label(time_frame, ":", style="body").grid(row=0, column=2)
        self._build_spinner(time_frame, self._start_m, 0, 50,
                            step=10, row=0, col=3)

        make_label(time_frame, "  →  ", style="body",
                   color=COLOR["text_muted"]).grid(row=0, column=4)

        # End time spinner
        make_label(time_frame, "End", style="small",
                   color=COLOR["text_secondary"]).grid(
            row=0, column=5, padx=(0, PAD["sm"])
        )
        self._build_spinner(time_frame, self._end_h, 0, 23, row=0, col=6)
        make_label(time_frame, ":", style="body").grid(row=0, column=7)
        self._build_spinner(time_frame, self._end_m, 0, 50,
                            step=10, row=0, col=8)

        # ── Action buttons ─────────────────────────────────────────────────
        btn_frame = ctk.CTkFrame(scroll, fg_color=COLOR["transparent"])
        btn_frame.grid(row=row, column=0, sticky="ew", pady=(PAD["sm"], 0))
        btn_frame.grid_columnconfigure(0, weight=1)
        row += 1

        make_button(
            btn_frame, "Save Changes",
            command=self._on_save_click,
            style="primary", height=46,
        ).grid(row=0, column=0, sticky="ew", pady=(0, PAD["sm"]))

        make_button(
            btn_frame, "🗑  Delete Activity",
            command=self._on_delete_click,
            style="danger", height=40,
        ).grid(row=1, column=0, sticky="ew")

    # ── Spinner ────────────────────────────────────────────────────────────
    def _build_spinner(self, parent, var: ctk.IntVar,
                       min_val: int, max_val: int,
                       step: int = 1, row: int = 0, col: int = 0):
        frame = ctk.CTkFrame(
            parent,
            fg_color=COLOR["bg_elevated"],
            corner_radius=RADIUS["md"],
            border_width=1,
            border_color=COLOR["border"],
        )
        frame.grid(row=row, column=col, padx=(0, PAD["xs"]))

        ctk.CTkButton(
            frame, text="▲",
            width=28, height=22,
            fg_color=COLOR["transparent"],
            hover_color=COLOR["primary_light"],
            text_color=COLOR["text_secondary"],
            font=FONT["small"],
            corner_radius=0,
            command=lambda: self._spin(var, step, min_val, max_val),
        ).pack()

        ctk.CTkLabel(
            frame,
            textvariable=var,
            font=FONT["mono"],
            text_color=COLOR["text_primary"],
            width=32,
        ).pack()

        ctk.CTkButton(
            frame, text="▼",
            width=28, height=22,
            fg_color=COLOR["transparent"],
            hover_color=COLOR["primary_light"],
            text_color=COLOR["text_secondary"],
            font=FONT["small"],
            corner_radius=0,
            command=lambda: self._spin(var, -step, min_val, max_val),
        ).pack()

    @staticmethod
    def _spin(var: ctk.IntVar, step: int, min_val: int, max_val: int):
        new_val = var.get() + step
        if new_val > max_val:
            new_val = min_val
        elif new_val < min_val:
            new_val = max_val
        var.set(new_val)

    @staticmethod
    def _parse_time(time_str: str) -> tuple[int, int]:
        try:
            h, m = time_str.split(":")
            # Round minutes to nearest 10
            m_rounded = round(int(m) / 10) * 10
            if m_rounded == 60:
                m_rounded = 50
            return int(h), m_rounded
        except Exception:
            return 9, 0

    # ── Helpers ────────────────────────────────────────────────────────────
    def _select_code(self, code: str):
        self._selected_code = code
        for c, btn in self._code_buttons.items():
            if c == code:
                _, _, clr, _ = PROGRESS_CODES[c]
                btn.configure(fg_color=clr, text_color="#FFFFFF")
            else:
                btn.configure(fg_color=COLOR["bg_elevated"],
                              text_color=COLOR["text_primary"])

    def _select_color(self, hex_color: str):
        self._selected_color = hex_color
        self._color_preview.configure(fg_color=hex_color)
        for c, sw in self._color_swatches.items():
            sw.configure(
                border_width=3 if c == hex_color else 0,
                border_color=COLOR["text_primary"],
            )

    def _on_save_click(self):
        sh = self._start_h.get()
        sm = self._start_m.get()
        eh = self._end_h.get()
        em = self._end_m.get()

        start_str = f"{sh:02d}:{sm:02d}"
        end_str   = f"{eh:02d}:{em:02d}"

        # Recalculate minutes
        start_total = sh * 60 + sm
        end_total   = eh * 60 + em
        minutes     = max(1, end_total - start_total)

        updated = dict(self._session)
        updated.update({
            "name":    self._name_var.get().strip() or self._session["name"],
            "code":    self._selected_code,
            "color":   self._selected_color,
            "start":   start_str,
            "end":     end_str,
            "minutes": minutes,
        })
        self._on_save(updated)
        self.destroy()

    def _on_delete_click(self):
        self._on_delete(self._session["id"])
        self.destroy()