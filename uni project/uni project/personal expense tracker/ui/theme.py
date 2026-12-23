import tkinter as tk
from tkinter import ttk

BG_MAIN = "#F1F5F9"
BG_CARD = "#FFFFFF"
BG_HEADER = "#0F172A"
PRIMARY = "#2563EB"
PRIMARY_DARK = "#1D4ED8"
SUCCESS = "#16A34A"
SUCCESS_BG = "#DCFCE7"
DANGER = "#DC2626"
DANGER_BG = "#FEE2E2"
WARNING = "#D97706"
TEXT_DARK = "#0F172A"
TEXT_MUTED = "#64748B"
BORDER = "#CBD5E1"
INPUT_BG = "#F8FAFC"

FONT_TITLE = ("Segoe UI", 20, "bold")
FONT_SUBTITLE = ("Segoe UI", 10)
FONT_HEADING = ("Segoe UI", 13, "bold")
FONT_LABEL = ("Segoe UI", 10, "bold")
FONT_BODY = ("Segoe UI", 10)
FONT_KPI = ("Segoe UI", 16, "bold")
FONT_SMALL = ("Segoe UI", 9)

EXPENSE_CATEGORIES = [
    "Food & Dining",
    "Transport & Fuel",
    "Rent & Utilities",
    "Shopping",
    "Health & Medical",
    "Education",
    "Entertainment",
    "Bills & Subscriptions",
    "Other",
]

INCOME_CATEGORIES = [
    "Salary",
    "Freelance",
    "Business",
    "Investment",
    "Gift",
    "Other",
]

ALL_CATEGORIES = sorted(set(EXPENSE_CATEGORIES + INCOME_CATEGORIES))


def center_window(window: tk.Tk, width: int, height: int) -> None:
    window.update_idletasks()
    screen_w = window.winfo_screenwidth()
    screen_h = window.winfo_screenheight()
    pos_x = max((screen_w - width) // 2, 0)
    pos_y = max((screen_h - height) // 2, 0)
    window.geometry(f"{width}x{height}+{pos_x}+{pos_y}")


def apply_ttk_styles() -> None:
    style = ttk.Style()
    style.theme_use("clam")

    style.configure(
        "Treeview",
        background=BG_CARD,
        foreground=TEXT_DARK,
        rowheight=30,
        fieldbackground=BG_CARD,
        font=FONT_BODY,
        borderwidth=0,
    )
    style.configure(
        "Treeview.Heading",
        background="#E2E8F0",
        foreground=TEXT_DARK,
        font=FONT_LABEL,
        relief="flat",
        padding=(6, 8),
    )
    style.map(
        "Treeview",
        background=[("selected", "#DBEAFE")],
        foreground=[("selected", TEXT_DARK)],
    )
    style.configure(
        "TCombobox",
        fieldbackground=INPUT_BG,
        background=BG_CARD,
        foreground=TEXT_DARK,
        padding=5,
    )


def create_styled_button(
    parent: tk.Widget,
    text: str,
    command,
    bg: str = PRIMARY,
    fg: str = "#FFFFFF",
    active_bg: str = PRIMARY_DARK,
    font=FONT_LABEL,
    padx: int = 14,
    pady: int = 8,
    width: int = 0,
) -> tk.Button:
    btn = tk.Button(
        parent,
        text=text,
        command=command,
        bg=bg,
        fg=fg,
        activebackground=active_bg,
        activeforeground=fg,
        font=font,
        relief="flat",
        bd=0,
        cursor="hand2",
        padx=padx,
        pady=pady,
    )
    if width > 0:
        btn.configure(width=width)
    return btn