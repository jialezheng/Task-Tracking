"""
ui/app.py — Main window and screen router.

Nav order (user-ranked):
  1. Today
  2. Review
  3. Plans
  4. Learn Log
  5. History
  6. Settings (bottom, separated)
"""

import customtkinter as ctk
from ui.theme import apply_theme, COLOR, FONT, PAD, RADIUS


class App(ctk.CTk):
    def __init__(self):
        apply_theme()
        super().__init__()

        from config import APP_TITLE, APP_WIDTH, APP_HEIGHT, MIN_WIDTH, MIN_HEIGHT
        self.title(APP_TITLE)
        self.geometry(f"{APP_WIDTH}x{APP_HEIGHT}")
        self.minsize(MIN_WIDTH, MIN_HEIGHT)
        self.configure(fg_color=COLOR["bg"])

        self._screens: dict[str, ctk.CTkFrame] = {}
        self._current_screen: str | None = None

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        self._build_sidebar()
        self._build_content_area()
        self.navigate("home")

    # ── Sidebar ────────────────────────────────────────────────────────────
    def _build_sidebar(self):
        self.sidebar = ctk.CTkFrame(
            self,
            width=210,
            fg_color=COLOR["bg_sidebar"],
            corner_radius=0,
            border_width=0,
        )
        self.sidebar.grid(row=0, column=0, sticky="nsew")
        self.sidebar.grid_propagate(False)
        self.sidebar.grid_columnconfigure(0, weight=1)
        self.sidebar.grid_rowconfigure(8, weight=1)  # pushes Settings down

        # ── Logo area ──────────────────────────────────────────────────────
        logo_frame = ctk.CTkFrame(
            self.sidebar, fg_color=COLOR["transparent"], corner_radius=0
        )
        logo_frame.grid(row=0, column=0, padx=PAD["md"], pady=(PAD["lg"], PAD["md"]), sticky="ew")

        # Purple circle icon
        icon_label = ctk.CTkLabel(
            logo_frame,
            text="◈",
            font=("Segoe UI", 20, "bold"),
            text_color=COLOR["text_on_primary"],
            fg_color=COLOR["primary"],
            corner_radius=RADIUS["sm"],
            width=36,
            height=36,
        )
        icon_label.pack(side="left", padx=(0, PAD["sm"]))

        ctk.CTkLabel(
            logo_frame,
            text="Study\nTracking",
            font=("Segoe UI", 12, "bold"),
            text_color=COLOR["text_primary"],
            justify="left",
        ).pack(side="left")

        # Divider
        ctk.CTkFrame(
            self.sidebar, height=1, fg_color=COLOR["border"], corner_radius=0
        ).grid(row=1, column=0, sticky="ew", padx=PAD["md"], pady=(0, PAD["sm"]))

        # ── Nav items ──────────────────────────────────────────────────────
        # (label, icon, screen_name)
        nav_items = [
            ("Today",     "⊞",  "home"),
            ("Review",    "◎",  "review"),
            ("Plans",     "▣",  "plans"),
            ("Learn Log", "✦",  "learn_log"),
            ("History",   "▤",  "history"),
        ]

        self._nav_buttons: dict[str, ctk.CTkButton] = {}
        for i, (label, icon, screen) in enumerate(nav_items):
            btn = self._make_nav_btn(label, icon, screen)
            btn.grid(row=i + 2, column=0, padx=PAD["sm"], pady=2, sticky="ew")
            self._nav_buttons[screen] = btn

        # ── Settings at bottom ─────────────────────────────────────────────
        settings_btn = self._make_nav_btn("Settings", "⚙", "settings")
        settings_btn.grid(row=9, column=0, padx=PAD["sm"], pady=(0, PAD["md"]), sticky="ew")
        self._nav_buttons["settings"] = settings_btn

    def _make_nav_btn(self, label: str, icon: str, screen: str) -> ctk.CTkButton:
        return ctk.CTkButton(
            self.sidebar,
            text=f"  {icon}   {label}",
            anchor="w",
            font=FONT["body"],
            fg_color=COLOR["transparent"],
            hover_color=COLOR["primary_light"],
            text_color=COLOR["text_secondary"],
            corner_radius=RADIUS["md"],
            height=42,
            command=lambda s=screen: self.navigate(s),
        )

    # ── Content area ───────────────────────────────────────────────────────
    def _build_content_area(self):
        self.content = ctk.CTkFrame(
            self, fg_color=COLOR["bg"], corner_radius=0
        )
        self.content.grid(row=0, column=1, sticky="nsew")
        self.content.grid_rowconfigure(0, weight=1)
        self.content.grid_columnconfigure(0, weight=1)

    # ── Navigation ─────────────────────────────────────────────────────────
    def navigate(self, screen_name: str, **kwargs):
        if self._current_screen and self._current_screen in self._screens:
            self._screens[self._current_screen].grid_remove()

        # Update button highlight states
        for name, btn in self._nav_buttons.items():
            if name == screen_name:
                btn.configure(
                    fg_color=COLOR["primary_light"],
                    text_color=COLOR["primary"],
                    font=FONT["body_bold"],
                )
            else:
                btn.configure(
                    fg_color=COLOR["transparent"],
                    text_color=COLOR["text_secondary"],
                    font=FONT["body"],
                )

        if screen_name not in self._screens:
            self._screens[screen_name] = self._load_screen(screen_name, **kwargs)

        self._screens[screen_name].grid(row=0, column=0, sticky="nsew")
        self._current_screen = screen_name

    def _load_screen(self, name: str, **kwargs) -> ctk.CTkFrame:
        if name == "home":
            from ui.home_screen import HomeScreen
            return HomeScreen(self.content, app=self)
        elif name == "review":
            from ui.review_screen import ReviewScreen
            return ReviewScreen(self.content, app=self)
        elif name == "learn_log":
            from ui.learn_log_screen import LearnLogScreen
            return LearnLogScreen(self.content, app=self)
        elif name == "end_day":
            from ui.end_day_screen import EndDayScreen
            return EndDayScreen(self.content, app=self, **kwargs)
        else:
            return self._placeholder_screen(name)

    def _placeholder_screen(self, name: str) -> ctk.CTkFrame:
        frame = ctk.CTkFrame(self.content, fg_color=COLOR["bg"], corner_radius=0)
        frame.grid_rowconfigure(0, weight=1)
        frame.grid_columnconfigure(0, weight=1)

        inner = ctk.CTkFrame(frame, fg_color=COLOR["transparent"])
        inner.grid(row=0, column=0)

        ctk.CTkLabel(
            inner,
            text="◈",
            font=("Segoe UI", 40),
            text_color=COLOR["primary_dim"],
        ).pack(pady=(0, PAD["sm"]))
        ctk.CTkLabel(
            inner,
            text=name.upper().replace("_", " "),
            font=FONT["title"],
            text_color=COLOR["text_muted"],
        ).pack()
        ctk.CTkLabel(
            inner,
            text="Coming soon",
            font=FONT["body"],
            text_color=COLOR["text_muted"],
        ).pack(pady=(4, 0))
        return frame

    # ── Helpers ────────────────────────────────────────────────────────────
    def refresh_screen(self, screen_name: str):
        if screen_name in self._screens:
            self._screens[screen_name].destroy()
            del self._screens[screen_name]
        if self._current_screen == screen_name:
            self.navigate(screen_name)


def run():
    app = App()
    app.mainloop()
