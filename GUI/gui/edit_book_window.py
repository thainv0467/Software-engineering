"""
Edit Book Window - Sửa thông tin sách
"""
import tkinter as tk
from tkinter import messagebox
from backend.services.book_service import get_book_by_id, update_book


class EditBookWindow:
    def __init__(self, root, book_id, on_success=None):
        self.root = root
        self.book_id = book_id
        self.on_success = on_success
        self.win = tk.Toplevel(root)
        self.win.title("Edit Book")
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
        self.quantity.grid(row=3, column=1, pady=4, padx=(8, 0))

        btns = tk.Frame(f)
        btns.grid(row=4, column=0, columnspan=2, pady=16)
        tk.Button(btns, text="Update", width=10, command=self._update).pack(side=tk.LEFT, padx=4)
        tk.Button(btns, text="Cancel", width=10, command=self.win.destroy).pack(side=tk.LEFT, padx=4)

        self._load_book()

    def _load_book(self):
        """Load thông tin sách hiện tại"""
        try:
            book = get_book_by_id(self.book_id)
            if book:
                # book: (id, title, author, isbn, quantity)
                self.title.insert(0, book[1] if len(book) > 1 else "")
                self.author.insert(0, book[2] if len(book) > 2 else "")
                self.isbn.insert(0, book[3] if len(book) > 3 else "")
                self.quantity.insert(0, str(book[4]) if len(book) > 4 else "0")
            else:
                messagebox.showerror("Error", "Book not found.", parent=self.win)
                self.win.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Error loading book: {str(e)}", parent=self.win)
            self.win.destroy()

    def _update(self):
        title = self.title.get().strip()
        author = self.author.get().strip()
        isbn = self.isbn.get().strip()
        qty_str = self.quantity.get().strip()

        if not title:
            messagebox.showerror("Edit Book", "Title is required.", parent=self.win)
            return
        if not author:
            messagebox.showerror("Edit Book", "Author is required.", parent=self.win)
            return
        try:
            qty = int(qty_str) if qty_str else 0
            if qty < 0:
                raise ValueError("Quantity must be >= 0")
        except ValueError:
            messagebox.showerror("Edit Book", "Quantity must be a valid number >= 0.", parent=self.win)
            return

        try:
            success, msg = update_book(self.book_id, title, author, isbn, qty)
            if success:
                messagebox.showinfo("Edit Book", msg, parent=self.win)
                self.win.destroy()
                if self.on_success:
                    self.on_success()
            else:
                messagebox.showerror("Edit Book", msg, parent=self.win)
        except Exception as e:
            messagebox.showerror("Error", f"Error: {str(e)}", parent=self.win)
