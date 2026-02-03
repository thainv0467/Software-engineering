"""
Librarian Home - Trang chủ cho thủ thư (Librarian)
"""
import tkinter as tk
from gui.manage_book_window import ManageBookWindow
from gui.approve_window import ApproveWindow
from gui.change_password_window import ChangePasswordWindow


class LibrarianHome:
    def __init__(self, root, user_info):
        self.root = root
        self.user_info = user_info
        self.username = user_info.get('username', 'Librarian')
        self.user_id = user_info.get('id')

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
            text="Librarian Home",
            font=("Arial", 14)
        ).pack(pady=5)

        tk.Button(
            self.frame,
            text="Manage Books",
            width=20,
            command=lambda: ManageBookWindow(root)
        ).pack(pady=5)

        tk.Button(
            self.frame,
            text="Approve Borrow Requests",
            width=20,
            command=lambda: ApproveWindow(root)
        ).pack(pady=5)

        tk.Button(
            self.frame,
            text="View All Books",
            width=20,
            command=self._view_all_books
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

    def _view_all_books(self):
        """Xem tất cả sách"""
        from gui.search_window import SearchWindow
        SearchWindow(self.root)

    def _logout(self):
        """Đăng xuất và quay về Guest Home"""
        from gui.guest_home import GuestHome
        for widget in self.root.winfo_children():
            widget.destroy()
        GuestHome(self.root)
