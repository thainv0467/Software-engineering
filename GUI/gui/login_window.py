import tkinter as tk
from tkinter import messagebox
from backend.services.user_service import login_user, login_by_phone


class LoginWindow:
    def __init__(self, root, on_success_callback=None):
        self.root = root
        self.on_success = on_success_callback
        self.win = tk.Toplevel(root)
        self.win.title("Login")
        self.win.geometry("350x250")
        self.win.transient(root)
        self.win.grab_set()

        f = tk.Frame(self.win, padx=20, pady=20)
        f.pack(fill=tk.BOTH, expand=True)

        # Login type selection
        tk.Label(f, text="Login Type:").grid(row=0, column=0, sticky=tk.W, pady=4)
        self.login_type = tk.StringVar(value="username")
        tk.Radiobutton(f, text="Username", variable=self.login_type, value="username", command=self._toggle_input).grid(row=0, column=1, sticky=tk.W, pady=4)
        tk.Radiobutton(f, text="Phone", variable=self.login_type, value="phone", command=self._toggle_input).grid(row=0, column=2, sticky=tk.W, pady=4)

        tk.Label(f, text="Username/Phone").grid(row=1, column=0, sticky=tk.W, pady=4)
        self.username = tk.Entry(f, width=24)
        self.username.grid(row=1, column=1, columnspan=2, pady=4, padx=(8, 0))

        tk.Label(f, text="Password").grid(row=2, column=0, sticky=tk.W, pady=4)
        self.password = tk.Entry(f, width=24, show="*")
        self.password.grid(row=2, column=1, columnspan=2, pady=4, padx=(8, 0))

        btns = tk.Frame(f)
        btns.grid(row=3, column=0, columnspan=3, pady=12)
        tk.Button(btns, text="Login", width=10, command=self._do_login).pack(side=tk.LEFT, padx=4)
        tk.Button(btns, text="Cancel", width=10, command=self.win.destroy).pack(side=tk.LEFT, padx=4)

    def _toggle_input(self):
        # Update label based on login type
        if self.login_type.get() == "phone":
            self.username.delete(0, tk.END)
            self.username.insert(0, "")
        else:
            self.username.delete(0, tk.END)
            self.username.insert(0, "")

    def _do_login(self):
        u = self.username.get().strip()
        p = self.password.get()
        if not u:
            field_name = "Phone number" if self.login_type.get() == "phone" else "Username"
            messagebox.showerror("Login", f"{field_name} is required.", parent=self.win)
            return
        if not p:
            messagebox.showerror("Login", "Password is required.", parent=self.win)
            return
        
        try:
            if self.login_type.get() == "phone":
                success, result = login_by_phone(u, p)
            else:
                success, result = login_user(u, p)
                
            if success:
                user_info, role = result
                messagebox.showinfo("Login", "Login successful!", parent=self.win)
                self.win.destroy()
                if self.on_success:
                    self.on_success(user_info, role)
            else:
                messagebox.showerror("Login", result, parent=self.win)
        except Exception as e:
            messagebox.showerror("Login", f"Error: {str(e)}", parent=self.win)
