"""ui/end_day_screen.py — End day + points. STUB."""
import customtkinter as ctk
from ui.theme import COLOR, FONT, PAD, make_label, make_button, make_card

class EndDayScreen(ctk.CTkFrame):
    def __init__(self, parent, app, **kwargs):
        super().__init__(parent, fg_color=COLOR["bg"], corner_radius=0, **kwargs)
        self.app = app
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        inner = ctk.CTkFrame(self, fg_color=COLOR["transparent"])
        inner.grid(row=0, column=0)
        ctk.CTkLabel(inner, text="⭐", font=("Segoe UI", 48), text_color=COLOR["gold"]).pack(pady=(0, PAD["sm"]))
        make_label(inner, "END DAY", style="title", color=COLOR["text_muted"]).pack()
        make_label(inner, "Coming in Step 4", style="body", color=COLOR["text_muted"]).pack(pady=(4, PAD["lg"]))
        make_button(inner, "← Back to Today", command=lambda: self.app.navigate("home"), style="secondary").pack()
