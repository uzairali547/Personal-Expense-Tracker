import tkinter as tk
from tkinter import messagebox

from database.db_manager import DatabaseManager
from ui import theme


class LoginWindow(tk.Frame):
    def __init__(
        self,
        master: tk.Tk,
        db: DatabaseManager,
        on_login_success,
        on_switch_register,
    ) -> None:
        super().__init__(master, bg=theme.BG_MAIN)
        self.db = db
        self.on_login_success = on_login_success
        self.on_switch_register = on_switch_register
        self.show_password_var = tk.BooleanVar(value=False)
        self._build_ui()

    def _build_ui(self) -> None:
        card = tk.Frame(
            self,
            bg=theme.BG_CARD,
            highlightbackground=theme.BORDER,
            highlightthickness=1,
            padx=36,
            pady=32,
        )
        card.place(relx=0.5, rely=0.5, anchor="center", width=420)

        tk.Label(
            card,
            text="Personal Expense Tracker",
            font=theme.FONT_TITLE,
            bg=theme.BG_CARD,
            fg=theme.TEXT_DARK,
        ).pack(anchor="center")

        tk.Label(
            card,
            text="Sign in to manage your income and expenses",
            font=theme.FONT_SUBTITLE,
            bg=theme.BG_CARD,
            fg=theme.TEXT_MUTED,
        ).pack(anchor="center", pady=(4, 24))

        tk.Label(
            card,
            text="Username or Email",
            font=theme.FONT_LABEL,
            bg=theme.BG_CARD,
            fg=theme.TEXT_DARK,
        ).pack(anchor="w")
        self.username_entry = tk.Entry(
            card,
            font=theme.FONT_BODY,
            bg=theme.INPUT_BG,
            fg=theme.TEXT_DARK,
            relief="solid",
            bd=1,
        )
        self.username_entry.pack(fill="x", ipady=7, pady=(4, 14))
        self.username_entry.focus_set()

        tk.Label(
            card,
            text="Password",
            font=theme.FONT_LABEL,
            bg=theme.BG_CARD,
            fg=theme.TEXT_DARK,
        ).pack(anchor="w")
        self.password_entry = tk.Entry(
            card,
            font=theme.FONT_BODY,
            bg=theme.INPUT_BG,
            fg=theme.TEXT_DARK,
            relief="solid",
            bd=1,
            show="*",
        )
        self.password_entry.pack(fill="x", ipady=7, pady=(4, 6))
        self.password_entry.bind("<Return>", lambda _e: self._handle_login())

        show_cb = tk.Checkbutton(
            card,
            text="Show Password",
            variable=self.show_password_var,
            command=self._toggle_password,
            bg=theme.BG_CARD,
            fg=theme.TEXT_MUTED,
            activebackground=theme.BG_CARD,
            font=theme.FONT_SMALL,
            cursor="hand2",
        )
        show_cb.pack(anchor="w", pady=(0, 18))

        login_btn = theme.create_styled_button(
            card,
            text="Login",
            command=self._handle_login,
            bg=theme.PRIMARY,
            active_bg=theme.PRIMARY_DARK,
            pady=10,
        )
        login_btn.pack(fill="x")

        footer = tk.Frame(card, bg=theme.BG_CARD)
        footer.pack(pady=(18, 0))

        tk.Label(
            footer,
            text="Don't have an account?",
            font=theme.FONT_BODY,
            bg=theme.BG_CARD,
            fg=theme.TEXT_MUTED,
        ).pack(side="left")

        register_link = tk.Button(
            footer,
            text="Register Here",
            command=self.on_switch_register,
            bg=theme.BG_CARD,
            fg=theme.PRIMARY,
            activebackground=theme.BG_CARD,
            activeforeground=theme.PRIMARY_DARK,
            font=theme.FONT_LABEL,
            bd=0,
            cursor="hand2",
        )
        register_link.pack(side="left", padx=(6, 0))

    def _toggle_password(self) -> None:
        self.password_entry.config(show="" if self.show_password_var.get() else "*")

    def _handle_login(self) -> None:
        identifier = self.username_entry.get().strip()
        password = self.password_entry.get()

        if not identifier or not password:
            messagebox.showwarning(
                "Missing Information", "Please enter both username/email and password."
            )
            return

        user = self.db.authenticate_user(identifier, password)
        if user:
            self.on_login_success(user)
        else:
            messagebox.showerror(
                "Login Failed", "Invalid username/email or password. Please try again."
            )