"""
ui/theme.py — STUDY TRACKING dark theme.

Backgrounds:   deep neutral dark, not pure black
Accent:        purple #9D6FF0 (brightened for dark bg contrast)
Rewards:       gold #F59E0B
Completion:    green #22C55E
Streaks:       coral #FF6B35
Text:          soft white, never harsh
"""

import customtkinter as ctk

# ── Palette ────────────────────────────────────────────────────────────────
COLOR = {
    # Backgrounds
    "bg":           "#0F0F13",   # main window
    "bg_surface":   "#1A1A24",   # cards
    "bg_elevated":  "#22223A",   # hovered / raised
    "bg_sidebar":   "#13131C",   # sidebar
    "bg_input":     "#1E1E2E",   # input fields

    # Borders
    "border":       "#2E2E45",
    "border_focus": "#9D6FF0",

    # Primary — Purple (brightened for dark bg)
    "primary":          "#9D6FF0",
    "primary_hover":    "#B28AF5",
    "primary_light":    "#2A1F4E",
    "primary_dim":      "#3D2B6B",

    # Gold — points, rewards
    "gold":             "#F59E0B",
    "gold_light":       "#2D2006",
    "gold_text":        "#FCD34D",

    # Green — completion
    "success":          "#22C55E",
    "success_light":    "#052E16",
    "success_text":     "#86EFAC",

    # Coral — streaks
    "streak":           "#FF6B35",
    "streak_light":     "#2D1306",

    # Danger
    "danger":           "#EF4444",
    "danger_light":     "#2D0A0A",

    # Text
    "text_primary":     "#FFFFFF",   # pure white for headings and important labels
    "text_secondary":   "#C4BBDF",   # light purple-tinted for supporting text
    "text_muted":       "#7A708F",   # genuinely muted, for timestamps/captions only
    "text_on_primary":  "#FFFFFF", 

    # Progress code colors (timeline blocks)
    "code_L":   "#9D6FF0",   # Learning   — purple
    "code_T":   "#22C55E",   # Task       — green
    "code_R":   "#38BDF8",   # Reflection — sky blue
    "code_M":   "#F59E0B",   # Meeting    — gold
    "code_P":   "#FF6B35",   # Planning   — coral
    "code_X":   "#3A3A4A",   # Unproductive — dark gray

    "transparent": "transparent",
}

# ── Typography ─────────────────────────────────────────────────────────────
FONT = {
    "display":    ("Segoe UI", 32, "bold"),
    "title":      ("Segoe UI", 22, "bold"),
    "subtitle":   ("Segoe UI", 16, "bold"),
    "body":       ("Segoe UI", 14),
    "body_bold":  ("Segoe UI", 14, "bold"),
    "small":      ("Segoe UI", 12),
    "small_bold": ("Segoe UI", 12, "bold"),
    "mono":       ("Consolas", 13),
    "points":     ("Segoe UI", 44, "bold"),
    "score_big":  ("Segoe UI", 36, "bold"),
    "code_badge": ("Segoe UI", 11, "bold"),
}

# ── Spacing ────────────────────────────────────────────────────────────────
PAD = {
    "xs": 4,
    "sm": 8,
    "md": 16,
    "lg": 24,
    "xl": 36,
}

RADIUS = {
    "sm":   6,
    "md":   12,
    "lg":   20,
    "pill": 999,
}

# ── CustomTkinter global setup ─────────────────────────────────────────────
def apply_theme():
    ctk.set_appearance_mode("dark")
    ctk.set_default_color_theme("blue")


# ── Widget factories ───────────────────────────────────────────────────────
def make_card(parent, elevated=False, **kwargs) -> ctk.CTkFrame:
    defaults = dict(
        fg_color=COLOR["bg_elevated"] if elevated else COLOR["bg_surface"],
        corner_radius=RADIUS["lg"],
        border_width=1,
        border_color=COLOR["border"],
    )
    defaults.update(kwargs)
    return ctk.CTkFrame(parent, **defaults)


def make_label(parent, text: str, style: str = "body",
               color: str = None, **kwargs) -> ctk.CTkLabel:
    return ctk.CTkLabel(
        parent,
        text=text,
        font=FONT.get(style, FONT["body"]),
        text_color=color or COLOR["text_primary"],
        **kwargs,
    )


def make_button(parent, text: str, command=None,
                style: str = "primary", **kwargs) -> ctk.CTkButton:
    presets = {
        "primary": dict(
            fg_color=COLOR["primary"],
            hover_color=COLOR["primary_hover"],
            text_color=COLOR["text_on_primary"],
            font=FONT["body_bold"],
            corner_radius=RADIUS["md"],
        ),
        "secondary": dict(
            fg_color=COLOR["bg_elevated"],
            hover_color=COLOR["primary_dim"],
            text_color=COLOR["primary"],
            font=FONT["body_bold"],
            border_width=2,
            border_color=COLOR["primary_dim"],
            corner_radius=RADIUS["md"],
        ),
        "success": dict(
            fg_color=COLOR["success"],
            hover_color="#16A34A",
            text_color="#FFFFFF",
            font=FONT["body_bold"],
            corner_radius=RADIUS["md"],
        ),
        "ghost": dict(
            fg_color=COLOR["transparent"],
            hover_color=COLOR["bg_elevated"],
            text_color=COLOR["text_secondary"],
            font=FONT["body"],
            corner_radius=RADIUS["md"],
            border_width=0,
        ),
        "danger": dict(
            fg_color=COLOR["danger"],
            hover_color="#DC2626",
            text_color="#FFFFFF",
            font=FONT["body_bold"],
            corner_radius=RADIUS["md"],
        ),
    }
    cfg = presets.get(style, presets["primary"])
    cfg.update(kwargs)
    return ctk.CTkButton(parent, text=text, command=command, **cfg)


def make_section_header(parent, text: str) -> ctk.CTkLabel:
    return ctk.CTkLabel(
        parent,
        text=text.upper(),
        font=FONT["small_bold"],
        text_color=COLOR["text_muted"],
    )


def make_divider(parent) -> ctk.CTkFrame:
    return ctk.CTkFrame(
        parent,
        height=1,
        fg_color=COLOR["border"],
        corner_radius=0,
    )


def make_badge(parent, text: str, color_key: str = "primary") -> ctk.CTkLabel:
    bg = COLOR.get(f"{color_key}_light", COLOR["primary_light"])
    fg = COLOR.get(color_key, COLOR["primary"])
    return ctk.CTkLabel(
        parent,
        text=text,
        font=FONT["code_badge"],
        text_color=fg,
        fg_color=bg,
        corner_radius=RADIUS["pill"],
        padx=8,
        pady=2,
    )   