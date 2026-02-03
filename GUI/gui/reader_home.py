"""
Reader Home - Trang chủ cho người đọc (Reader)
"""
import tkinter as tk
from gui.search_window import SearchWindow
from gui.borrow_window import BorrowWindow
from gui.return_window import ReturnWindow
from gui.change_password_window import ChangePasswordWindow


class ReaderHome:
    def __init__(self, root, user_info):
        self.root = root
        self.user_info = user_info
        self.user_id = user_info.get('id')
        self.username = user_info.get('username', 'Reader')

        # Clear existing widgets
        for widget in root.winfo_children():
            widget.destroy()

        self.frame = tk.Frame(root)
        self.frame.pack(pady=40)

        tk.Label(
            self.frame,
            text=f"Welcome, {self.username}!",
            font=("Arial", 16, "bold")
        ).pack(pady=10)

        tk.Label(
            self.frame,
            text="Reader Home",
            font=("Arial", 14)
        ).pack(pady=5)

        tk.Button(
            self.frame,
            text="Search Book",
            width=20,
            command=lambda: SearchWindow(root)
        ).pack(pady=5)

        tk.Button(
            self.frame,
            text="Borrow Book",
            width=20,
            command=lambda: BorrowWindow(root, self.user_id)
        ).pack(pady=5)

        tk.Button(
            self.frame,
            text="Return Book",
            width=20,
            command=lambda: ReturnWindow(root, self.user_id)
        ).pack(pady=5)

        tk.Button(
            self.frame,
            text="My Borrowed Books",
            width=20,
            command=self._show_my_borrows
        ).pack(pady=5)

        tk.Button(
            self.frame,
            text="Change Password",
            width=20,
            command=lambda: ChangePasswordWindow(root, self.user_id)
        ).pack(pady=5)

        tk.Button(
            self.frame,
            text="Logout",
            width=20,
            command=self._logout
        ).pack(pady=10)

    def _show_my_borrows(self):
        """Hiển thị danh sách sách đã mượn"""
        ReturnWindow(self.root, self.user_id)

    def _logout(self):
        """Đăng xuất và quay về Guest Home"""
        from gui.guest_home import GuestHome
        for widget in self.root.winfo_children():
            widget.destroy()
        GuestHome(self.root)
