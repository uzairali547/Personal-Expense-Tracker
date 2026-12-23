import tkinter as tk
from typing import Dict, Optional

from database.db_manager import DatabaseManager
from ui import DashboardWindow, LoginWindow, RegisterWindow, theme


class ExpenseTrackerApp(tk.Tk):
    def __init__(self) -> None:
        super().__init__()
        self.title("Personal Expense Tracker")
        self.configure(bg=theme.BG_MAIN)
        self.db = DatabaseManager()
        self.current_frame: Optional[tk.Frame] = None

        theme.apply_ttk_styles()
        self.show_login()

    def _switch_frame(
        self, frame: tk.Frame, width: int, height: int, resizable: bool = False
    ) -> None:
        if self.current_frame is not None:
            self.current_frame.destroy()
        self.current_frame = frame
        self.current_frame.pack(fill="both", expand=True)
        self.resizable(resizable, resizable)
        self.minsize(width if resizable else 0, height if resizable else 0)
        theme.center_window(self, width, height)

    def show_login(self) -> None:
        frame = LoginWindow(
            master=self,
            db=self.db,
            on_login_success=self.show_dashboard,
            on_switch_register=self.show_register,
        )
        self._switch_frame(frame, width=500, height=500, resizable=False)

    def show_register(self) -> None:
        frame = RegisterWindow(
            master=self,
            db=self.db,
            on_switch_login=self.show_login,
        )
        self._switch_frame(frame, width=520, height=620, resizable=False)

    def show_dashboard(self, user: Dict) -> None:
        frame = DashboardWindow(
            master=self,
            db=self.db,
            user=user,
            on_logout=self.show_login,
        )
        self._switch_frame(frame, width=1160, height=700, resizable=True)


if __name__ == "__main__":
    app = ExpenseTrackerApp()
    app.mainloop()