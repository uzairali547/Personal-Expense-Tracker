import csv
from datetime import datetime
import tkinter as tk
from tkinter import filedialog, messagebox, ttk
from typing import Dict, Optional

from database.db_manager import DatabaseManager
from ui import theme


class DashboardWindow(tk.Frame):
    def __init__(
        self,
        master: tk.Tk,
        db: DatabaseManager,
        user: Dict,
        on_logout,
    ) -> None:
        super().__init__(master, bg=theme.BG_MAIN)
        self.db = db
        self.user = user
        self.on_logout = on_logout
        self.selected_trans_id: Optional[int] = None

        self._build_header()
        self._build_kpi_section()
        self._build_main_content()
        self.refresh_data()

    def _build_header(self) -> None:
        header = tk.Frame(self, bg=theme.BG_HEADER, padx=24, pady=14)
        header.pack(fill="x")

        left = tk.Frame(header, bg=theme.BG_HEADER)
        left.pack(side="left")

        tk.Label(
            left,
            text="Personal Expense Tracker",
            font=("Segoe UI", 16, "bold"),
            bg=theme.BG_HEADER,
            fg="#FFFFFF",
        ).pack(anchor="w")

        tk.Label(
            left,
            text=f"Welcome back, {self.user['full_name']} (@{self.user['username']})",
            font=theme.FONT_SMALL,
            bg=theme.BG_HEADER,
            fg="#94A3B8",
        ).pack(anchor="w")

        right = tk.Frame(header, bg=theme.BG_HEADER)
        right.pack(side="right")

        theme.create_styled_button(
            right,
            text="Category Summary",
            command=self._show_summary_popup,
            bg="#334155",
            active_bg="#475569",
            padx=12,
            pady=6,
            font=theme.FONT_SMALL,
        ).pack(side="left", padx=(0, 8))

        theme.create_styled_button(
            right,
            text="Export CSV",
            command=self._export_csv,
            bg=theme.PRIMARY,
            active_bg=theme.PRIMARY_DARK,
            padx=12,
            pady=6,
            font=theme.FONT_SMALL,
        ).pack(side="left", padx=(0, 8))

        theme.create_styled_button(
            right,
            text="Logout",
            command=self._confirm_logout,
            bg=theme.DANGER,
            active_bg="#B91C1C",
            padx=12,
            pady=6,
            font=theme.FONT_SMALL,
        ).pack(side="left")

    def _build_kpi_section(self) -> None:
        kpi_frame = tk.Frame(self, bg=theme.BG_MAIN, padx=20, pady=14)
        kpi_frame.pack(fill="x")

        for col in range(4):
            kpi_frame.columnconfigure(col, weight=1, uniform="kpi")

        self.balance_label = self._create_kpi_card(
            kpi_frame, 0, "Net Balance", "Rs. 0.00", theme.PRIMARY
        )
        self.income_label = self._create_kpi_card(
            kpi_frame, 1, "Total Income", "Rs. 0.00", theme.SUCCESS
        )
        self.expense_label = self._create_kpi_card(
            kpi_frame, 2, "Total Expense", "Rs. 0.00", theme.DANGER
        )
        self.count_label = self._create_kpi_card(
            kpi_frame, 3, "Total Records", "0", theme.WARNING
        )

    def _create_kpi_card(
        self, parent: tk.Frame, col: int, title: str, value: str, accent: str
    ) -> tk.Label:
        card = tk.Frame(
            parent,
            bg=theme.BG_CARD,
            highlightbackground=theme.BORDER,
            highlightthickness=1,
        )
        card.grid(row=0, column=col, sticky="ew", padx=6)

        tk.Frame(card, bg=accent, height=4).pack(fill="x")

        inner = tk.Frame(card, bg=theme.BG_CARD, padx=16, pady=12)
        inner.pack(fill="x")

        tk.Label(
            inner,
            text=title,
            font=theme.FONT_SMALL,
            bg=theme.BG_CARD,
            fg=theme.TEXT_MUTED,
        ).pack(anchor="w")

        val_label = tk.Label(
            inner,
            text=value,
            font=theme.FONT_KPI,
            bg=theme.BG_CARD,
            fg=theme.TEXT_DARK,
        )
        val_label.pack(anchor="w", pady=(4, 0))
        return val_label

    def _build_main_content(self) -> None:
        container = tk.Frame(self, bg=theme.BG_MAIN, padx=26, pady=4)
        container.pack(fill="both", expand=True, pady=(0, 18))

        container.columnconfigure(0, weight=0)
        container.columnconfigure(1, weight=1)
        container.rowconfigure(0, weight=1)

        self._build_form_panel(container)
        self._build_table_panel(container)

    def _build_form_panel(self, parent: tk.Frame) -> None:
        panel = tk.Frame(
            parent,
            bg=theme.BG_CARD,
            highlightbackground=theme.BORDER,
            highlightthickness=1,
            padx=20,
            pady=18,
            width=310,
        )
        panel.grid(row=0, column=0, sticky="ns", padx=(0, 14))
        panel.pack_propagate(False)

        self.form_title = tk.Label(
            panel,
            text="Add Transaction",
            font=theme.FONT_HEADING,
            bg=theme.BG_CARD,
            fg=theme.TEXT_DARK,
        )
        self.form_title.pack(anchor="w", pady=(0, 12))

        tk.Label(
            panel, text="Type", font=theme.FONT_LABEL, bg=theme.BG_CARD, fg=theme.TEXT_DARK
        ).pack(anchor="w")
        self.type_var = tk.StringVar(value="Expense")
        self.type_combo = ttk.Combobox(
            panel,
            textvariable=self.type_var,
            values=["Expense", "Income"],
            state="readonly",
            font=theme.FONT_BODY,
        )
        self.type_combo.pack(fill="x", pady=(3, 10))
        self.type_combo.bind("<<ComboboxSelected>>", self._on_type_change)

        tk.Label(
            panel,
            text="Category",
            font=theme.FONT_LABEL,
            bg=theme.BG_CARD,
            fg=theme.TEXT_DARK,
        ).pack(anchor="w")
        self.category_var = tk.StringVar(value=theme.EXPENSE_CATEGORIES[0])
        self.category_combo = ttk.Combobox(
            panel,
            textvariable=self.category_var,
            values=theme.EXPENSE_CATEGORIES,
            state="readonly",
            font=theme.FONT_BODY,
        )
        self.category_combo.pack(fill="x", pady=(3, 10))

        tk.Label(
            panel,
            text="Amount (Rs.)",
            font=theme.FONT_LABEL,
            bg=theme.BG_CARD,
            fg=theme.TEXT_DARK,
        ).pack(anchor="w")
        self.amount_entry = tk.Entry(
            panel,
            font=theme.FONT_BODY,
            bg=theme.INPUT_BG,
            fg=theme.TEXT_DARK,
            relief="solid",
            bd=1,
        )
        self.amount_entry.pack(fill="x", ipady=6, pady=(3, 10))

        tk.Label(
            panel,
            text="Date (YYYY-MM-DD)",
            font=theme.FONT_LABEL,
            bg=theme.BG_CARD,
            fg=theme.TEXT_DARK,
        ).pack(anchor="w")
        self.date_entry = tk.Entry(
            panel,
            font=theme.FONT_BODY,
            bg=theme.INPUT_BG,
            fg=theme.TEXT_DARK,
            relief="solid",
            bd=1,
        )
        self.date_entry.insert(0, datetime.today().strftime("%Y-%m-%d"))
        self.date_entry.pack(fill="x", ipady=6, pady=(3, 10))

        tk.Label(
            panel,
            text="Description",
            font=theme.FONT_LABEL,
            bg=theme.BG_CARD,
            fg=theme.TEXT_DARK,
        ).pack(anchor="w")
        self.desc_entry = tk.Entry(
            panel,
            font=theme.FONT_BODY,
            bg=theme.INPUT_BG,
            fg=theme.TEXT_DARK,
            relief="solid",
            bd=1,
        )
        self.desc_entry.pack(fill="x", ipady=6, pady=(3, 16))

        self.save_btn = theme.create_styled_button(
            panel,
            text="Add Transaction",
            command=self._handle_save,
            bg=theme.SUCCESS,
            active_bg="#15803D",
            pady=9,
        )
        self.save_btn.pack(fill="x", pady=(0, 8))

        self.clear_btn = theme.create_styled_button(
            panel,
            text="Clear Form",
            command=self._reset_form,
            bg="#64748B",
            active_bg="#475569",
            pady=8,
        )
        self.clear_btn.pack(fill="x")

        tk.Label(
            panel,
            text="Tip: Double-click any row in the\ntable to edit it quickly.",
            font=theme.FONT_SMALL,
            bg=theme.BG_CARD,
            fg=theme.TEXT_MUTED,
            justify="left",
        ).pack(anchor="w", pady=(18, 0))

    def _build_table_panel(self, parent: tk.Frame) -> None:
        panel = tk.Frame(
            parent,
            bg=theme.BG_CARD,
            highlightbackground=theme.BORDER,
            highlightthickness=1,
            padx=18,
            pady=16,
        )
        panel.grid(row=0, column=1, sticky="nsew")

        filter_bar = tk.Frame(panel, bg=theme.BG_CARD)
        filter_bar.pack(fill="x", pady=(0, 12))

        tk.Label(
            filter_bar,
            text="Search:",
            font=theme.FONT_LABEL,
            bg=theme.BG_CARD,
            fg=theme.TEXT_DARK,
        ).pack(side="left")

        self.search_var = tk.StringVar()
        self.search_entry = tk.Entry(
            filter_bar,
            textvariable=self.search_var,
            font=theme.FONT_BODY,
            bg=theme.INPUT_BG,
            relief="solid",
            bd=1,
            width=20,
        )
        self.search_entry.pack(side="left", ipady=4, padx=(6, 12))
        self.search_entry.bind("<KeyRelease>", lambda _e: self.refresh_table())

        tk.Label(
            filter_bar,
            text="Type:",
            font=theme.FONT_LABEL,
            bg=theme.BG_CARD,
            fg=theme.TEXT_DARK,
        ).pack(side="left")
        self.filter_type_var = tk.StringVar(value="All")
        filter_type_combo = ttk.Combobox(
            filter_bar,
            textvariable=self.filter_type_var,
            values=["All", "Expense", "Income"],
            state="readonly",
            width=10,
            font=theme.FONT_BODY,
        )
        filter_type_combo.pack(side="left", padx=(6, 12))
        filter_type_combo.bind("<<ComboboxSelected>>", lambda _e: self.refresh_table())

        tk.Label(
            filter_bar,
            text="Category:",
            font=theme.FONT_LABEL,
            bg=theme.BG_CARD,
            fg=theme.TEXT_DARK,
        ).pack(side="left")
        self.filter_cat_var = tk.StringVar(value="All")
        filter_cat_combo = ttk.Combobox(
            filter_bar,
            textvariable=self.filter_cat_var,
            values=["All"] + theme.ALL_CATEGORIES,
            state="readonly",
            width=16,
            font=theme.FONT_BODY,
        )
        filter_cat_combo.pack(side="left", padx=(6, 10))
        filter_cat_combo.bind("<<ComboboxSelected>>", lambda _e: self.refresh_table())

        theme.create_styled_button(
            filter_bar,
            text="Reset Filters",
            command=self._reset_filters,
            bg="#E2E8F0",
            fg=theme.TEXT_DARK,
            active_bg="#CBD5E1",
            padx=10,
            pady=4,
            font=theme.FONT_SMALL,
        ).pack(side="left")

        table_frame = tk.Frame(panel, bg=theme.BG_CARD)
        table_frame.pack(fill="both", expand=True)

        columns = ("id", "date", "type", "category", "description", "amount")
        self.tree = ttk.Treeview(
            table_frame,
            columns=columns,
            show="headings",
            selectmode="browse",
        )

        self.tree.heading("id", text="ID")
        self.tree.heading("date", text="Date")
        self.tree.heading("type", text="Type")
        self.tree.heading("category", text="Category")
        self.tree.heading("description", text="Description")
        self.tree.heading("amount", text="Amount")

        self.tree.column("id", width=50, anchor="center", stretch=False)
        self.tree.column("date", width=105, anchor="center", stretch=False)
        self.tree.column("type", width=85, anchor="center", stretch=False)
        self.tree.column("category", width=150, anchor="w", stretch=False)
        self.tree.column("description", width=220, anchor="w", stretch=True)
        self.tree.column("amount", width=120, anchor="e", stretch=False)

        self.tree.tag_configure("income", foreground=theme.SUCCESS)
        self.tree.tag_configure("expense", foreground=theme.DANGER)

        v_scroll = ttk.Scrollbar(table_frame, orient="vertical", command=self.tree.yview)
        h_scroll = ttk.Scrollbar(table_frame, orient="horizontal", command=self.tree.xview)
        self.tree.configure(yscrollcommand=v_scroll.set, xscrollcommand=h_scroll.set)

        self.tree.grid(row=0, column=0, sticky="nsew")
        v_scroll.grid(row=0, column=1, sticky="ns")
        h_scroll.grid(row=1, column=0, sticky="ew")

        table_frame.rowconfigure(0, weight=1)
        table_frame.columnconfigure(0, weight=1)

        self.tree.bind("<Double-1>", lambda _e: self._load_selected_for_edit())

        action_bar = tk.Frame(panel, bg=theme.BG_CARD)
        action_bar.pack(fill="x", pady=(12, 0))

        theme.create_styled_button(
            action_bar,
            text="Edit Selected",
            command=self._load_selected_for_edit,
            bg=theme.PRIMARY,
            active_bg=theme.PRIMARY_DARK,
            padx=12,
            pady=6,
            font=theme.FONT_SMALL,
        ).pack(side="left", padx=(0, 8))

        theme.create_styled_button(
            action_bar,
            text="Delete Selected",
            command=self._handle_delete,
            bg=theme.DANGER,
            active_bg="#B91C1C",
            padx=12,
            pady=6,
            font=theme.FONT_SMALL,
        ).pack(side="left")

    def _on_type_change(self, _event=None) -> None:
        selected_type = self.type_var.get()
        cats = (
            theme.EXPENSE_CATEGORIES
            if selected_type == "Expense"
            else theme.INCOME_CATEGORIES
        )
        self.category_combo.configure(values=cats)
        if self.category_var.get() not in cats:
            self.category_var.set(cats[0])

    def _validate_form(self):
        trans_type = self.type_var.get()
        category = self.category_var.get().strip()
        amount_text = self.amount_entry.get().strip().replace(",", "")
        date_str = self.date_entry.get().strip()
        description = self.desc_entry.get().strip()

        if not category:
            messagebox.showwarning("Validation Error", "Please select a category.")
            return None

        try:
            amount = float(amount_text)
            if amount <= 0:
                raise ValueError
        except ValueError:
            messagebox.showwarning(
                "Invalid Amount", "Please enter a valid positive number for the amount."
            )
            return None

        try:
            datetime.strptime(date_str, "%Y-%m-%d")
        except ValueError:
            messagebox.showwarning(
                "Invalid Date", "Please enter the date in YYYY-MM-DD format."
            )
            return None

        return trans_type, category, amount, description, date_str

    def _handle_save(self) -> None:
        validated = self._validate_form()
        if not validated:
            return

        trans_type, category, amount, description, date_str = validated

        if self.selected_trans_id is None:
            ok, msg = self.db.add_transaction(
                self.user["id"], trans_type, category, amount, description, date_str
            )
        else:
            ok, msg = self.db.update_transaction(
                self.selected_trans_id,
                self.user["id"],
                trans_type,
                category,
                amount,
                description,
                date_str,
            )

        if ok:
            self._reset_form()
            self.refresh_data()
            messagebox.showinfo("Success", msg)
        else:
            messagebox.showerror("Error", msg)

    def _load_selected_for_edit(self) -> None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select Record", "Please select a transaction to edit.")
            return

        values = self.tree.item(selected[0], "values")
        trans_id, date_str, trans_type, category, description, amount_display = values

        self.selected_trans_id = int(trans_id)
        self.type_var.set(trans_type)
        self._on_type_change()
        self.category_var.set(category)

        clean_amount = amount_display.replace("Rs.", "").replace(",", "").strip()
        self.amount_entry.delete(0, tk.END)
        self.amount_entry.insert(0, clean_amount)

        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, date_str)

        self.desc_entry.delete(0, tk.END)
        self.desc_entry.insert(0, description)

        self.form_title.config(text=f"Edit Transaction #{trans_id}")
        self.save_btn.config(
            text="Update Transaction", bg=theme.PRIMARY, activebackground=theme.PRIMARY_DARK
        )

    def _handle_delete(self) -> None:
        selected = self.tree.selection()
        if not selected:
            messagebox.showinfo("Select Record", "Please select a transaction to delete.")
            return

        values = self.tree.item(selected[0], "values")
        trans_id = int(values[0])

        confirm = messagebox.askyesno(
            "Confirm Delete",
            f"Are you sure you want to delete transaction #{trans_id}?",
        )
        if not confirm:
            return

        ok, msg = self.db.delete_transaction(trans_id, self.user["id"])
        if ok:
            if self.selected_trans_id == trans_id:
                self._reset_form()
            self.refresh_data()
            messagebox.showinfo("Deleted", msg)
        else:
            messagebox.showerror("Error", msg)

    def _reset_form(self) -> None:
        self.selected_trans_id = None
        self.type_var.set("Expense")
        self._on_type_change()
        self.amount_entry.delete(0, tk.END)
        self.date_entry.delete(0, tk.END)
        self.date_entry.insert(0, datetime.today().strftime("%Y-%m-%d"))
        self.desc_entry.delete(0, tk.END)

        self.form_title.config(text="Add Transaction")
        self.save_btn.config(
            text="Add Transaction", bg=theme.SUCCESS, activebackground="#15803D"
        )

    def _reset_filters(self) -> None:
        self.search_var.set("")
        self.filter_type_var.set("All")
        self.filter_cat_var.set("All")
        self.refresh_table()

    def refresh_data(self) -> None:
        summary = self.db.get_summary(self.user["id"])
        self.balance_label.config(text=f"Rs. {summary['balance']:,.2f}")
        self.income_label.config(text=f"Rs. {summary['total_income']:,.2f}")
        self.expense_label.config(text=f"Rs. {summary['total_expense']:,.2f}")
        self.count_label.config(text=str(summary["count"]))
        self.refresh_table()

    def refresh_table(self) -> None:
        for item in self.tree.get_children():
            self.tree.delete(item)

        rows = self.db.get_transactions(
            self.user["id"],
            search_text=self.search_var.get(),
            category_filter=self.filter_cat_var.get(),
            type_filter=self.filter_type_var.get(),
        )

        for trans_id, trans_type, category, amount, description, date_str in rows:
            tag = "income" if trans_type == "Income" else "expense"
            self.tree.insert(
                "",
                tk.END,
                values=(
                    trans_id,
                    date_str,
                    trans_type,
                    category,
                    description,
                    f"Rs. {amount:,.2f}",
                ),
                tags=(tag,),
            )

    def _export_csv(self) -> None:
        rows = self.db.get_transactions(
            self.user["id"],
            search_text=self.search_var.get(),
            category_filter=self.filter_cat_var.get(),
            type_filter=self.filter_type_var.get(),
        )
        if not rows:
            messagebox.showinfo("No Data", "There are no transactions to export.")
            return

        file_path = filedialog.asksaveasfilename(
            defaultextension=".csv",
            filetypes=[("CSV Files", "*.csv")],
            initialfile=f"expenses_{self.user['username']}.csv",
            title="Export Transactions to CSV",
        )
        if not file_path:
            return

        try:
            with open(file_path, "w", newline="", encoding="utf-8") as csv_file:
                writer = csv.writer(csv_file)
                writer.writerow(["ID", "Type", "Category", "Amount (Rs.)", "Description", "Date"])
                writer.writerows(rows)
            messagebox.showinfo("Exported", f"Transactions exported successfully to:\n{file_path}")
        except OSError as exc:
            messagebox.showerror("Export Error", f"Could not save CSV file:\n{exc}")

    def _show_summary_popup(self) -> None:
        popup = tk.Toplevel(self)
        popup.title("Expense Breakdown by Category")
        popup.geometry("520x420")
        popup.configure(bg=theme.BG_CARD)
        popup.resizable(False, False)
        popup.transient(self.master)
        popup.grab_set()

        tk.Label(
            popup,
            text="Spending by Category",
            font=theme.FONT_HEADING,
            bg=theme.BG_CARD,
            fg=theme.TEXT_DARK,
        ).pack(pady=(16, 4))

        breakdown = self.db.get_category_breakdown(self.user["id"], "Expense")
        if not breakdown:
            tk.Label(
                popup,
                text="No expense records yet.",
                font=theme.FONT_BODY,
                bg=theme.BG_CARD,
                fg=theme.TEXT_MUTED,
            ).pack(pady=40)
            return

        total_expense = sum(amount for _, amount in breakdown)
        canvas = tk.Canvas(
            popup,
            bg=theme.BG_CARD,
            highlightthickness=0,
            width=480,
            height=330,
        )
        canvas.pack(padx=20, pady=12)

        bar_colors = [
            "#2563EB",
            "#DC2626",
            "#16A34A",
            "#D97706",
            "#7C3AED",
            "#0891B2",
            "#DB2777",
            "#4F46E5",
            "#64748B",
        ]

        y = 14
        max_bar_width = 240
        for idx, (category, amount) in enumerate(breakdown):
            ratio = amount / total_expense if total_expense > 0 else 0
            bar_w = max(int(ratio * max_bar_width), 4)
            color = bar_colors[idx % len(bar_colors)]

            canvas.create_text(
                8,
                y + 10,
                text=category[:18],
                anchor="w",
                font=theme.FONT_SMALL,
                fill=theme.TEXT_DARK,
            )
            canvas.create_rectangle(
                145, y + 2, 145 + max_bar_width, y + 18, fill="#E2E8F0", outline=""
            )
            canvas.create_rectangle(
                145, y + 2, 145 + bar_w, y + 18, fill=color, outline=""
            )
            canvas.create_text(
                395,
                y + 10,
                text=f"Rs. {amount:,.0f} ({ratio * 100:.0f}%)",
                anchor="w",
                font=theme.FONT_SMALL,
                fill=theme.TEXT_MUTED,
            )
            y += 34

    def _confirm_logout(self) -> None:
        if messagebox.askyesno("Logout", "Are you sure you want to log out?"):
            self.on_logout()