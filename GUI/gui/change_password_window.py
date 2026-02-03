"""
Change Password Window - Đổi mật khẩu
"""
import tkinter as tk
from tkinter import messagebox
from backend.services.user_service import change_password


class ChangePasswordWindow:
    def __init__(self, root, user_id):
        self.root = root
        self.user_id = user_id
        self.win = tk.Toplevel(root)
        self.win.title("Change Password")
        self.win.geometry("360x200")
        self.win.transient(root)
        self.win.grab_set()

        f = tk.Frame(self.win, padx=20, pady=20)
        f.pack(fill=tk.BOTH, expand=True)

        tk.Label(f, text="Current Password").grid(row=0, column=0, sticky=tk.W, pady=4)
        self.old_password = tk.Entry(f, width=24, show="*")
        self.old_password.grid(row=0, column=1, pady=4, padx=(8, 0))

        tk.Label(f, text="New Password").grid(row=1, column=0, sticky=tk.W, pady=4)
        self.new_password = tk.Entry(f, width=24, show="*")
        self.new_password.grid(row=1, column=1, pady=4, padx=(8, 0))

        tk.Label(f, text="Confirm New").grid(row=2, column=0, sticky=tk.W, pady=4)
        self.confirm = tk.Entry(f, width=24, show="*")
        self.confirm.grid(row=2, column=1, pady=4, padx=(8, 0))

        btns = tk.Frame(f)
        btns.grid(row=3, column=0, columnspan=2, pady=12)
        tk.Button(btns, text="Change", width=10, command=self._change).pack(side=tk.LEFT, padx=4)
        tk.Button(btns, text="Cancel", width=10, command=self.win.destroy).pack(side=tk.LEFT, padx=4)

    def _change(self):
        old = self.old_password.get()
        new = self.new_password.get()
        confirm = self.confirm.get()

        if not old:
            messagebox.showerror("Change Password", "Current password is required.", parent=self.win)
            return
        if not new:
            messagebox.showerror("Change Password", "New password is required.", parent=self.win)
            return
        if new != confirm:
            messagebox.showerror("Change Password", "New password and confirm do not match.", parent=self.win)
            return

        try:
            success, msg = change_password(self.user_id, old, new)
            if success:
                messagebox.showinfo("Change Password", msg, parent=self.win)
                self.win.destroy()
            else:
                messagebox.showerror("Change Password", msg, parent=self.win)
        except Exception as e:
            messagebox.showerror("Error", f"Error: {str(e)}", parent=self.win)
