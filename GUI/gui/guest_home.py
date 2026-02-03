import tkinter as tk
from gui.login_window import LoginWindow
from gui.register_window import RegisterWindow
from gui.search_window import SearchWindow
from gui.reader_home import ReaderHome
from gui.librarian_home import LibrarianHome


class GuestHome:
    def __init__(self, root):
        self.root = root

        self.frame = tk.Frame(root)
        self.frame.pack(pady=40)

        tk.Label(
            self.frame,
            text="Guest Home",
            font=("Arial", 16)
        ).pack(pady=10)

        tk.Button(
            self.frame,
            text="Search Book",
            width=20,
            command=lambda: SearchWindow(root)
        ).pack(pady=5)

        tk.Button(
            self.frame,
            text="Login",
            width=20,
            command=lambda: LoginWindow(root, on_success_callback=self._on_login_success)
        ).pack(pady=5)

        tk.Button(
            self.frame,
            text="Register",
            width=20,
            command=lambda: RegisterWindow(root)
        ).pack(pady=5)

    def _on_login_success(self, user_info, role):
        """Callback khi login thành công"""
        # Clear guest home
        for widget in self.root.winfo_children():
            widget.destroy()
        
        # Chuyển đến trang chủ tương ứng
        if role and role.lower() == "librarian":
            LibrarianHome(self.root, user_info)
        else:
            ReaderHome(self.root, user_info)
