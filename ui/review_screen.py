"""ui/review_screen.py — AAR review. STUB."""
import customtkinter as ctk
from ui.theme import COLOR, FONT, PAD, make_label, make_card

class ReviewScreen(ctk.CTkFrame):
    def __init__(self, parent, app, **kwargs):
        super().__init__(parent, fg_color=COLOR["bg"], corner_radius=0, **kwargs)
        self.app = app
        self.grid_rowconfigure(0, weight=1)
        self.grid_columnconfigure(0, weight=1)
        inner = ctk.CTkFrame(self, fg_color=COLOR["transparent"])
        inner.grid(row=0, column=0)
        ctk.CTkLabel(inner, text="◎", font=("Segoe UI", 40), text_color=COLOR["primary_dim"]).pack(pady=(0, PAD["sm"]))
        make_label(inner, "REVIEW", style="title", color=COLOR["text_muted"]).pack()
        make_label(inner, "Coming in Step 5", style="body", color=COLOR["text_muted"]).pack(pady=(4,0))
