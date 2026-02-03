"""
Manage Book Window - Quản lý sách (cho Librarian)
"""
import tkinter as tk
from tkinter import ttk, messagebox
from backend.services.book_service import get_all_books
from gui.add_book_window import AddBookWindow
from gui.edit_book_window import EditBookWindow
from gui.view_book_window import ViewBookWindow


class ManageBookWindow:
    def __init__(self, root):
        self.root = root
        self.win = tk.Toplevel(root)
        self.win.title("Manage Books")
        self.win.geometry("800x550")
        self.win.transient(root)

        f = tk.Frame(self.win, padx=16, pady=16)
        f.pack(fill=tk.BOTH, expand=True)

        # Header with buttons
        header = tk.Frame(f)
        header.pack(fill=tk.X, pady=(0, 8))
        tk.Label(header, text="Book Management", font=("Arial", 12, "bold")).pack(side=tk.LEFT)
        
        btn_header = tk.Frame(header)
        btn_header.pack(side=tk.RIGHT)
        tk.Button(btn_header, text="Add Book", width=12, command=self._add_book).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_header, text="Edit Selected", width=12, command=self._edit_book).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_header, text="View Selected", width=12, command=self._view_book).pack(side=tk.LEFT, padx=2)
        tk.Button(btn_header, text="Delete", width=10, command=self._delete_book).pack(side=tk.LEFT, padx=2)

        # Books list
        cols = ("ID", "Title", "Author", "ISBN", "Quantity")
        self.tree = ttk.Treeview(f, columns=cols, show="headings", height=18)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=80 if c == "ID" else 140)
        sb = ttk.Scrollbar(f, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

        # Double-click to view details
        self.tree.bind("<Double-1>", lambda e: self._view_book())

        # Bottom buttons
        btn_frame = tk.Frame(f)
        btn_frame.pack(fill=tk.X, pady=(8, 0))
        tk.Button(btn_frame, text="Refresh", width=10, command=self._refresh).pack(side=tk.LEFT, padx=4)
        tk.Button(btn_frame, text="Close", width=10, command=self.win.destroy).pack(side=tk.LEFT)

        self._refresh()

    def _refresh(self):
        """Load danh sách sách"""
        for i in self.tree.get_children():
            self.tree.delete(i)
        try:
            books = get_all_books()
            for book in books:
                # book: (id, title, author, isbn, quantity)
                self.tree.insert("", tk.END, values=book)
        except Exception as e:
            messagebox.showerror("Error", f"Error: {str(e)}", parent=self.win)

    def _add_book(self):
        AddBookWindow(self.root, on_success=self._refresh)

    def _view_book(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("View", "Please select a book to view.", parent=self.win)
            return
        
        item = self.tree.item(selected[0])
        book_id = item['values'][0]
        ViewBookWindow(self.root, book_id)

    def _edit_book(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Edit", "Please select a book to edit.", parent=self.win)
            return
        
        item = self.tree.item(selected[0])
        book_id = item['values'][0]
        EditBookWindow(self.root, book_id, on_success=self._refresh)

    def _delete_book(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Delete", "Please select a book to delete.", parent=self.win)
            return
        
        item = self.tree.item(selected[0])
        book_id = item['values'][0]
        title = item['values'][1]

        if not messagebox.askyesno("Delete", f"Are you sure you want to delete '{title}'?", parent=self.win):
            return

        try:
            from backend.services.book_service import delete_book
            success, msg = delete_book(book_id)
            if success:
                messagebox.showinfo("Delete", msg, parent=self.win)
                self._refresh()
            else:
                messagebox.showerror("Delete", msg, parent=self.win)
        except Exception as e:
            messagebox.showerror("Error", f"Error: {str(e)}", parent=self.win)
