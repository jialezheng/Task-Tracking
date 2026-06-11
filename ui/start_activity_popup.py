"""
ui/start_activity_popup.py — Popup for starting a new activity session.
"""

import customtkinter as ctk
from ui.theme import COLOR, FONT, PAD, RADIUS, make_label, make_button
from core.data_store import get_today
from config import PROGRESS_CODES

PRESET_COLORS = [
    "#9D6FF0",  # purple
    "#22C55E",  # green
    "#38BDF8",  # sky blue
    "#F59E0B",  # gold
    "#FF6B35",  # coral
    "#F472B6",  # pink
    "#FB7185",  # rose
    "#34D399",  # emerald
]

STARTER_SUGGESTIONS = [
    "Study / Reading",
    "Assignment",
    "Project Work",
    "Lecture / Class",
    "Review Notes",
    "Exercise",
]


class StartActivityPopup(ctk.CTkToplevel):
    def __init__(self, parent, on_start: callable):
        super().__init__(parent)
        self.on_start = on_start
        self._selected_color = PRESET_COLORS[0]
        self._selected_code  = "L"
        self._more_colors_open = False

        self.title("Start Activity")
        self.geometry("500x660")
        self.resizable(False, False)
        self.configure(fg_color=COLOR["bg"])
        self.grab_set()
        self.focus()

        self.update_idletasks()
        px = parent.winfo_rootx() + parent.winfo_width()  // 2 - 250
        py = parent.winfo_rooty() + parent.winfo_height() // 2 - 330
        self.geometry(f"+{px}+{py}")

        self._build()

    def _build(self):
        scroll = ctk.CTkScrollableFrame(
            self, fg_color=COLOR["bg"], corner_radius=0,
            scrollbar_button_color=COLOR["border"],
        )
        scroll.pack(fill="both", expand=True, padx=PAD["lg"], pady=PAD["lg"])
        scroll.grid_columnconfigure(0, weight=1)
        self._scroll = scroll

        row = 0

        # ── Title ──────────────────────────────────────────────────────────
        make_label(scroll, "Start Activity", style="subtitle").grid(
            row=row, column=0, sticky="w", pady=(0, PAD["md"])
        )
        row += 1

        # ── Task name ──────────────────────────────────────────────────────
        make_label(scroll, "TASK NAME", style="small_bold",
                   color=COLOR["text_muted"]).grid(
            row=row, column=0, sticky="w", pady=(0, PAD["xs"])
        )
        row += 1

        self._name_var = ctk.StringVar()
        self._name_entry = ctk.CTkEntry(
            scroll,
            textvariable=self._name_var,
            placeholder_text="What are you working on?",
            font=FONT["body"],
            fg_color=COLOR["bg_input"],
            border_color=COLOR["border"],
            border_width=1,
            text_color=COLOR["text_primary"],
            placeholder_text_color=COLOR["text_muted"],
            corner_radius=RADIUS["md"],
            height=42,
        )
        self._name_entry.grid(row=row, column=0, sticky="ew", pady=(0, PAD["sm"]))
        row += 1

        # ── Suggestions ────────────────────────────────────────────────────
        make_label(scroll, "SUGGESTIONS", style="small_bold",
                   color=COLOR["text_muted"]).grid(
            row=row, column=0, sticky="w", pady=(0, PAD["xs"])
        )
        row += 1

        suggestions_frame = ctk.CTkFrame(scroll, fg_color=COLOR["transparent"])
        suggestions_frame.grid(row=row, column=0, sticky="ew", pady=(0, PAD["md"]))
        row += 1

        past_names   = self._get_past_task_names()
        all_suggestions = list(dict.fromkeys(past_names + STARTER_SUGGESTIONS))

        for i, suggestion in enumerate(all_suggestions[:9]):
            col = i % 3
            r   = i // 3
            btn = ctk.CTkButton(
                suggestions_frame,
                text=suggestion,
                font=FONT["small"],
                fg_color=COLOR["bg_elevated"],
                hover_color=COLOR["primary_light"],
                text_color=COLOR["text_primary"],
                corner_radius=RADIUS["pill"],
                height=30,
                command=lambda s=suggestion: self._name_var.set(s),
            )
            btn.grid(row=r, column=col, padx=(0, PAD["xs"]), pady=2, sticky="ew")
            suggestions_frame.grid_columnconfigure(col, weight=1)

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
        for i, (code, (label, _, _)) in enumerate(PROGRESS_CODES.items()):
            col = i % 3
            r   = i // 3
            btn = ctk.CTkButton(
                code_frame,
                text=f"{code} · {label}",
                font=FONT["small_bold"],
                fg_color=COLOR["bg_elevated"],
                hover_color=COLOR["primary_light"],
                text_color=COLOR["text_primary"],
                corner_radius=RADIUS["md"],
                height=36,
                command=lambda c=code: self._select_code(c),
            )
            btn.grid(row=r, column=col, padx=(0, PAD["xs"]), pady=2, sticky="ew")
            code_frame.grid_columnconfigure(col, weight=1)
            self._code_buttons[code] = btn

        self._select_code("L")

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
            swatch = ctk.CTkButton(
                color_row,
                text="",
                width=36, height=36,
                fg_color=hex_color,
                hover_color=hex_color,
                corner_radius=RADIUS["md"],
                border_width=0,
                command=lambda c=hex_color: self._select_color(c),
            )
            swatch.grid(row=0, column=i, padx=(0, PAD["xs"]))
            self._color_swatches[hex_color] = swatch

        # "More Colors" button
        self._more_btn = ctk.CTkButton(
            color_row,
            text="＋",
            width=36, height=36,
            fg_color=COLOR["bg_elevated"],
            hover_color=COLOR["primary_light"],
            text_color=COLOR["text_primary"],
            font=FONT["body_bold"],
            corner_radius=RADIUS["md"],
            command=self._toggle_more_colors,
        )
        self._more_btn.grid(row=0, column=len(PRESET_COLORS), padx=(PAD["xs"], 0))

        # Color preview strip
        self._color_preview = ctk.CTkFrame(
            scroll, height=10,
            fg_color=self._selected_color,
            corner_radius=RADIUS["pill"],
        )
        self._color_preview.grid(row=row, column=0, sticky="ew", pady=(0, PAD["sm"]))
        row += 1

        # ── RGB sliders (hidden until "More Colors" clicked) ───────────────
        self._slider_frame = ctk.CTkFrame(
            scroll,
            fg_color=COLOR["bg_surface"],
            corner_radius=RADIUS["md"],
            border_width=1,
            border_color=COLOR["border"],
        )
        # Not gridded yet — shown on demand
        self._slider_row_index = row
        row += 1

        self._build_rgb_sliders()

        # ── Start button ───────────────────────────────────────────────────
        make_button(
            scroll, "▶   START TRACKING",
            command=self._on_start,
            style="primary",
            height=48,
        ).grid(row=row, column=0, sticky="ew", pady=(PAD["sm"], 0))

    def _build_rgb_sliders(self):
        f = self._slider_frame
        f.grid_columnconfigure(1, weight=1)

        # Parse current color into R, G, B
        r, g, b = self._hex_to_rgb(self._selected_color)
        self._r_var = ctk.IntVar(value=r)
        self._g_var = ctk.IntVar(value=g)
        self._b_var = ctk.IntVar(value=b)

        # Live swatch inside slider panel
        self._rgb_preview = ctk.CTkFrame(
            f, width=40, height=40,
            fg_color=self._selected_color,
            corner_radius=RADIUS["md"],
        )
        self._rgb_preview.grid(row=0, column=0, rowspan=3,
                               padx=PAD["md"], pady=PAD["md"])

        channels = [
            ("R", self._r_var, "#FF4444"),
            ("G", self._g_var, "#44CC44"),
            ("B", self._b_var, "#4488FF"),
        ]
        for i, (label, var, clr) in enumerate(channels):
            ctk.CTkLabel(
                f, text=label, font=FONT["small_bold"],
                text_color=clr, width=16,
            ).grid(row=i, column=1, padx=(0, PAD["xs"]), pady=(PAD["sm"] if i == 0 else 2, 0))

            slider = ctk.CTkSlider(
                f, from_=0, to=255,
                variable=var,
                button_color=clr,
                button_hover_color=clr,
                progress_color=clr,
                fg_color=COLOR["bg_elevated"],
                command=lambda _=None: self._on_slider_change(),
            )
            slider.grid(row=i, column=2, sticky="ew",
                        padx=(0, PAD["md"]),
                        pady=(PAD["sm"] if i == 0 else 2,
                              PAD["md"] if i == 2 else 0))
            f.grid_columnconfigure(2, weight=1)

            # Numeric readout
            lbl = ctk.CTkLabel(
                f, textvariable=var,
                font=FONT["mono"], text_color=COLOR["text_secondary"],
                width=30,
            )
            lbl.grid(row=i, column=3, padx=(PAD["xs"], PAD["md"]),
                     pady=(PAD["sm"] if i == 0 else 2,
                           PAD["md"] if i == 2 else 0))

    def _toggle_more_colors(self):
        if self._more_colors_open:
            self._slider_frame.grid_remove()
            self._more_colors_open = False
            self._more_btn.configure(text="＋")
        else:
            self._slider_frame.grid(
                row=self._slider_row_index, column=0,
                sticky="ew", pady=(0, PAD["sm"]),
                in_=self._scroll,
            )
            self._more_colors_open = True
            self._more_btn.configure(text="✕")

    def _on_slider_change(self, *_):
        r = self._r_var.get()
        g = self._g_var.get()
        b = self._b_var.get()
        hex_color = f"#{r:02X}{g:02X}{b:02X}"
        self._selected_color = hex_color
        self._color_preview.configure(fg_color=hex_color)
        self._rgb_preview.configure(fg_color=hex_color)
        # Deselect preset swatches
        for swatch in self._color_swatches.values():
            swatch.configure(border_width=0)

    def _select_color(self, hex_color: str):
        self._selected_color = hex_color
        self._color_preview.configure(fg_color=hex_color)
        for c, swatch in self._color_swatches.items():
            swatch.configure(
                border_width=3 if c == hex_color else 0,
                border_color=COLOR["text_primary"],
            )
        # Sync sliders if open
        r, g, b = self._hex_to_rgb(hex_color)
        self._r_var.set(r)
        self._g_var.set(g)
        self._b_var.set(b)
        if hasattr(self, "_rgb_preview"):
            self._rgb_preview.configure(fg_color=hex_color)

    def _select_code(self, code: str):
        self._selected_code = code
        for c, btn in self._code_buttons.items():
            if c == code:
                btn.configure(
                    fg_color=COLOR["primary"],
                    text_color=COLOR["text_on_primary"],
                )
            else:
                btn.configure(
                    fg_color=COLOR["bg_elevated"],
                    text_color=COLOR["text_primary"],
                )

    @staticmethod
    def _hex_to_rgb(hex_color: str) -> tuple[int, int, int]:
        hex_color = hex_color.lstrip("#")
        if len(hex_color) != 6:
            return (150, 100, 240)
        return (
            int(hex_color[0:2], 16),
            int(hex_color[2:4], 16),
            int(hex_color[4:6], 16),
        )

    def _get_past_task_names(self) -> list[str]:
        try:
            sessions = get_today().get("sessions", [])
            seen, unique = set(), []
            for s in sessions:
                n = s["name"]
                if n not in seen:
                    seen.add(n)
                    unique.append(n)
            return unique
        except Exception:
            return []

    def _on_start(self):
        name = self._name_var.get().strip()
        if not name:
            self._name_entry.configure(border_color=COLOR["danger"])
            return
        self._name_entry.configure(border_color=COLOR["border"])
        self.on_start({
            "name":  name,
            "code":  self._selected_code,
            "color": self._selected_color,
        })
        self.destroy()