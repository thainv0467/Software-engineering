"""
View Book Window - Xem chi tiết sách
"""
import tkinter as tk
from tkinter import messagebox
from backend.services.book_service import get_book_by_id


class ViewBookWindow:
    def __init__(self, root, book_id):
        self.root = root
        self.book_id = book_id
        self.win = tk.Toplevel(root)
        self.win.title("Book Details")
        self.win.geometry("400x280")
        self.win.transient(root)
        self.win.grab_set()

        f = tk.Frame(self.win, padx=20, pady=20)
        f.pack(fill=tk.BOTH, expand=True)

        tk.Label(f, text="Book Details", font=("Arial", 12, "bold")).pack(pady=(0, 12))

        self.title_label = tk.Label(f, text="Title:", anchor=tk.W)
        self.title_label.pack(fill=tk.X, pady=4)
        self.title_value = tk.Label(f, text="", anchor=tk.W, font=("Arial", 10))
        self.title_value.pack(fill=tk.X, pady=2)

        self.author_label = tk.Label(f, text="Author:", anchor=tk.W)
        self.author_label.pack(fill=tk.X, pady=4)
        self.author_value = tk.Label(f, text="", anchor=tk.W, font=("Arial", 10))
        self.author_value.pack(fill=tk.X, pady=2)

        self.isbn_label = tk.Label(f, text="ISBN:", anchor=tk.W)
        self.isbn_label.pack(fill=tk.X, pady=4)
        self.isbn_value = tk.Label(f, text="", anchor=tk.W, font=("Arial", 10))
        self.isbn_value.pack(fill=tk.X, pady=2)

        self.quantity_label = tk.Label(f, text="Available Quantity:", anchor=tk.W)
        self.quantity_label.pack(fill=tk.X, pady=4)
        self.quantity_value = tk.Label(f, text="", anchor=tk.W, font=("Arial", 10))
        self.quantity_value.pack(fill=tk.X, pady=2)

        tk.Button(f, text="Close", width=10, command=self.win.destroy).pack(pady=12)

        self._load_book()

    def _load_book(self):
        try:
            book = get_book_by_id(self.book_id)
            if book:
                # book: (id, title, author, isbn, quantity)
                self.title_value.config(text=book[1] if len(book) > 1 else "N/A")
                self.author_value.config(text=book[2] if len(book) > 2 else "N/A")
                self.isbn_value.config(text=book[3] if len(book) > 3 else "N/A")
                self.quantity_value.config(text=str(book[4]) if len(book) > 4 else "0")
            else:
                messagebox.showerror("Error", "Book not found.", parent=self.win)
                self.win.destroy()
        except Exception as e:
            messagebox.showerror("Error", f"Error loading book: {str(e)}", parent=self.win)
            self.win.destroy()
