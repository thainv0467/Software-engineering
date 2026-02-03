import tkinter as tk
from tkinter import messagebox
from backend.services.user_service import register_user


class RegisterWindow:
    def __init__(self, root):
        self.root = root
        self.win = tk.Toplevel(root)
        self.win.title("Register")
        self.win.geometry("360x260")
        self.win.transient(root)
        self.win.grab_set()

        f = tk.Frame(self.win, padx=20, pady=20)
        f.pack(fill=tk.BOTH, expand=True)

        tk.Label(f, text="Username").grid(row=0, column=0, sticky=tk.W, pady=4)
        self.username = tk.Entry(f, width=24)
        self.username.grid(row=0, column=1, pady=4, padx=(8, 0))

        tk.Label(f, text="Password").grid(row=1, column=0, sticky=tk.W, pady=4)
        self.password = tk.Entry(f, width=24, show="*")
        self.password.grid(row=1, column=1, pady=4, padx=(8, 0))

        tk.Label(f, text="Confirm").grid(row=2, column=0, sticky=tk.W, pady=4)
        self.confirm = tk.Entry(f, width=24, show="*")
        self.confirm.grid(row=2, column=1, pady=4, padx=(8, 0))

        tk.Label(f, text="Phone *").grid(row=3, column=0, sticky=tk.W, pady=4)
        self.phone = tk.Entry(f, width=24)
        self.phone.grid(row=3, column=1, pady=4, padx=(8, 0))

        tk.Label(f, text="Email (opt)").grid(row=4, column=0, sticky=tk.W, pady=4)
        self.email = tk.Entry(f, width=24)
        self.email.grid(row=4, column=1, pady=4, padx=(8, 0))

        btns = tk.Frame(f)
        btns.grid(row=5, column=0, columnspan=2, pady=12)
        tk.Button(btns, text="Register", width=10, command=self._do_register).pack(side=tk.LEFT, padx=4)
        tk.Button(btns, text="Cancel", width=10, command=self.win.destroy).pack(side=tk.LEFT, padx=4)

    def _do_register(self):
        u = self.username.get().strip()
        p = self.password.get()
        c = self.confirm.get()
        phone = self.phone.get().strip()
        e = self.email.get().strip()
        if not u:
            messagebox.showerror("Register", "Username is required.", parent=self.win)
            return
        if not p:
            messagebox.showerror("Register", "Password is required.", parent=self.win)
            return
        if p != c:
            messagebox.showerror("Register", "Password and confirm do not match.", parent=self.win)
            return
        if not phone:
            messagebox.showerror("Register", "Phone number is required.", parent=self.win)
            return
        if not phone.isdigit() or len(phone) < 10:
            messagebox.showerror("Register", "Invalid phone number format (must be at least 10 digits).", parent=self.win)
            return
        try:
            success, msg = register_user(u, p, e, phone)
            if success:
                messagebox.showinfo("Register", msg, parent=self.win)
                self.win.destroy()
            else:
                messagebox.showerror("Register", msg, parent=self.win)
        except Exception as e:
            messagebox.showerror("Register", f"Error: {str(e)}", parent=self.win)
