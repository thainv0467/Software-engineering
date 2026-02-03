import tkinter as tk
from tkinter import ttk, messagebox
from backend.services.search_service import search_books
from gui.view_book_window import ViewBookWindow


class SearchWindow:
    def __init__(self, root):
        self.root = root
        self.win = tk.Toplevel(root)
        self.win.title("Search Book")
        self.win.geometry("640x380")
        self.win.transient(root)

        f = tk.Frame(self.win, padx=16, pady=16)
        f.pack(fill=tk.BOTH, expand=True)

        row0 = tk.Frame(f)
        row0.pack(fill=tk.X, pady=(0, 8))
        tk.Label(row0, text="Search (title / author / ISBN):").pack(side=tk.LEFT, padx=(0, 8))
        self.query = tk.Entry(row0, width=40)
        self.query.pack(side=tk.LEFT, padx=(0, 8))
        self.query.bind("<Return>", lambda e: self._search())
        tk.Button(row0, text="Search", width=10, command=self._search).pack(side=tk.LEFT, padx=4)
        tk.Button(row0, text="Show all", width=10, command=self._show_all).pack(side=tk.LEFT)

        cols = ("id", "Title", "Author", "ISBN", "Quantity")
        self.tree = ttk.Treeview(f, columns=cols, show="headings", height=12)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=80 if c == "id" else 140)
        sb = ttk.Scrollbar(f, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

        # Double-click to view details
        self.tree.bind("<Double-1>", lambda e: self._view_selected())

        self._show_all()

    def _search(self):
        self._run_search(self.query.get().strip())

    def _show_all(self):
        self.query.delete(0, tk.END)
        self._run_search("")

    def _run_search(self, q: str):
        for i in self.tree.get_children():
            self.tree.delete(i)
        try:
            books = search_books(q)
            for book in books:
                # book format: (id, title, author, isbn, quantity)
                self.tree.insert("", tk.END, values=book)
        except Exception as e:
            messagebox.showerror("Search Error", f"Error: {str(e)}", parent=self.win)

    def _view_selected(self):
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            book_id = item['values'][0]
            ViewBookWindow(self.root, book_id)
