"""
Add Book Window - Thêm sách mới
"""
import tkinter as tk
from tkinter import messagebox
from backend.services.book_service import add_book


class AddBookWindow:
    def __init__(self, root, on_success=None):
        self.root = root
        self.on_success = on_success
        self.win = tk.Toplevel(root)
        self.win.title("Add Book")
        self.win.geometry("400x280")
        self.win.transient(root)
        self.win.grab_set()

        f = tk.Frame(self.win, padx=20, pady=20)
        f.pack(fill=tk.BOTH, expand=True)

        tk.Label(f, text="Title *").grid(row=0, column=0, sticky=tk.W, pady=4)
        self.title = tk.Entry(f, width=30)
        self.title.grid(row=0, column=1, pady=4, padx=(8, 0))

        tk.Label(f, text="Author *").grid(row=1, column=0, sticky=tk.W, pady=4)
        self.author = tk.Entry(f, width=30)
        self.author.grid(row=1, column=1, pady=4, padx=(8, 0))

        tk.Label(f, text="ISBN").grid(row=2, column=0, sticky=tk.W, pady=4)
        self.isbn = tk.Entry(f, width=30)
        self.isbn.grid(row=2, column=1, pady=4, padx=(8, 0))

        tk.Label(f, text="Quantity *").grid(row=3, column=0, sticky=tk.W, pady=4)
        self.quantity = tk.Entry(f, width=30)
        self.quantity.insert(0, "1")
        self.quantity.grid(row=3, column=1, pady=4, padx=(8, 0))

        btns = tk.Frame(f)
        btns.grid(row=4, column=0, columnspan=2, pady=16)
        tk.Button(btns, text="Add", width=10, command=self._add).pack(side=tk.LEFT, padx=4)
        tk.Button(btns, text="Cancel", width=10, command=self.win.destroy).pack(side=tk.LEFT, padx=4)

    def _add(self):
        title = self.title.get().strip()
        author = self.author.get().strip()
        isbn = self.isbn.get().strip()
        qty_str = self.quantity.get().strip()

        if not title:
            messagebox.showerror("Add Book", "Title is required.", parent=self.win)
            return
        if not author:
            messagebox.showerror("Add Book", "Author is required.", parent=self.win)
            return
        try:
            qty = int(qty_str) if qty_str else 1
            if qty < 0:
                raise ValueError("Quantity must be >= 0")
        except ValueError:
            messagebox.showerror("Add Book", "Quantity must be a valid number >= 0.", parent=self.win)
            return

        try:
            success, msg = add_book(title, author, isbn, qty)
            if success:
                messagebox.showinfo("Add Book", msg, parent=self.win)
                self.win.destroy()
                if self.on_success:
                    self.on_success()
            else:
                messagebox.showerror("Add Book", msg, parent=self.win)
        except Exception as e:
            messagebox.showerror("Error", f"Error: {str(e)}", parent=self.win)
