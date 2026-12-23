import tkinter as tk
from tkinter import messagebox

from database.db_manager import DatabaseManager
from ui import theme


class RegisterWindow(tk.Frame):
    def __init__(
        self,
        master: tk.Tk,
        db: DatabaseManager,
        on_switch_login,
    ) -> None:
        super().__init__(master, bg=theme.BG_MAIN)
        self.db = db
        self.on_switch_login = on_switch_login
        self.show_password_var = tk.BooleanVar(value=False)
        self._build_ui()

    def _build_ui(self) -> None:
        card = tk.Frame(
            self,
            bg=theme.BG_CARD,
            highlightbackground=theme.BORDER,
            highlightthickness=1,
            padx=36,
            pady=28,
        )
        card.place(relx=0.5, rely=0.5, anchor="center", width=440)

        tk.Label(
            card,
            text="Create Account",
            font=theme.FONT_TITLE,
            bg=theme.BG_CARD,
            fg=theme.TEXT_DARK,
        ).pack(anchor="center")

        tk.Label(
            card,
            text="Start tracking your personal finances today",
            font=theme.FONT_SUBTITLE,
            bg=theme.BG_CARD,
            fg=theme.TEXT_MUTED,
        ).pack(anchor="center", pady=(4, 18))

        self.name_entry = self._add_field(card, "Full Name")
        self.username_entry = self._add_field(card, "Username")
        self.email_entry = self._add_field(card, "Email Address")
        self.password_entry = self._add_field(card, "Password", show="*")
        self.confirm_entry = self._add_field(card, "Confirm Password", show="*")
        self.confirm_entry.bind("<Return>", lambda _e: self._handle_register())

        show_cb = tk.Checkbutton(
            card,
            text="Show Passwords",
            variable=self.show_password_var,
            command=self._toggle_passwords,
            bg=theme.BG_CARD,
            fg=theme.TEXT_MUTED,
            activebackground=theme.BG_CARD,
            font=theme.FONT_SMALL,
            cursor="hand2",
        )
        show_cb.pack(anchor="w", pady=(0, 14))

        register_btn = theme.create_styled_button(
            card,
            text="Register",
            command=self._handle_register,
            bg=theme.SUCCESS,
            active_bg="#15803D",
            pady=10,
        )
        register_btn.pack(fill="x")

        footer = tk.Frame(card, bg=theme.BG_CARD)
        footer.pack(pady=(16, 0))

        tk.Label(
            footer,
            text="Already have an account?",
            font=theme.FONT_BODY,
            bg=theme.BG_CARD,
            fg=theme.TEXT_MUTED,
        ).pack(side="left")

        login_link = tk.Button(
            footer,
            text="Back to Login",
            command=self.on_switch_login,
            bg=theme.BG_CARD,
            fg=theme.PRIMARY,
            activebackground=theme.BG_CARD,
            activeforeground=theme.PRIMARY_DARK,
            font=theme.FONT_LABEL,
            bd=0,
            cursor="hand2",
        )
        login_link.pack(side="left", padx=(6, 0))

    def _add_field(self, parent: tk.Widget, label: str, show: str = "") -> tk.Entry:
        tk.Label(
            parent,
            text=label,
            font=theme.FONT_LABEL,
            bg=theme.BG_CARD,
            fg=theme.TEXT_DARK,
        ).pack(anchor="w")
        entry = tk.Entry(
            parent,
            font=theme.FONT_BODY,
            bg=theme.INPUT_BG,
            fg=theme.TEXT_DARK,
            relief="solid",
            bd=1,
            show=show,
        )
        entry.pack(fill="x", ipady=6, pady=(3, 10))
        return entry

    def _toggle_passwords(self) -> None:
        mask = "" if self.show_password_var.get() else "*"
        self.password_entry.config(show=mask)
        self.confirm_entry.config(show=mask)

    def _handle_register(self) -> None:
        full_name = self.name_entry.get().strip()
        username = self.username_entry.get().strip()
        email = self.email_entry.get().strip()
        password = self.password_entry.get()
        confirm = self.confirm_entry.get()

        if not full_name or not username or not email or not password or not confirm:
            messagebox.showwarning("Validation Error", "Please fill in all fields.")
            return

        if len(username) < 3 or " " in username:
            messagebox.showwarning(
                "Invalid Username",
                "Username must be at least 3 characters and contain no spaces.",
            )
            return

        if "@" not in email or "." not in email.split("@")[-1]:
            messagebox.showwarning("Invalid Email", "Please enter a valid email address.")
            return

        if len(password) < 6:
            messagebox.showwarning(
                "Weak Password", "Password must be at least 6 characters long."
            )
            return

        if password != confirm:
            messagebox.showerror("Password Mismatch", "Passwords do not match.")
            return

        success, message = self.db.register_user(full_name, username, email, password)
        if success:
            messagebox.showinfo("Success", message)
            self.on_switch_login()
        else:
            messagebox.showerror("Registration Failed", message)