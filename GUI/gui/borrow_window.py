"""
Borrow Window - Cửa sổ mượn sách
"""
import tkinter as tk
from datetime import datetime, timedelta
from tkinter import ttk, messagebox
from backend.services.search_service import search_books
from backend.services.borrow_service import request_borrow, auto_return_overdue_books
from gui.view_book_window import ViewBookWindow
from gui.calendar_helper import show_calendar


class BorrowWindow:
    def __init__(self, root, user_id):
        self.root = root
        self.user_id = user_id
        self.win = tk.Toplevel(root)
        self.win.title("Borrow Book")
        self.win.geometry("700x550")
        self.win.transient(root)

        f = tk.Frame(self.win, padx=16, pady=16)
        f.pack(fill=tk.BOTH, expand=True)

        # Search section
        search_frame = tk.Frame(f)
        search_frame.pack(fill=tk.X, pady=(0, 8))
        tk.Label(search_frame, text="Search:").pack(side=tk.LEFT, padx=(0, 8))
        self.query = tk.Entry(search_frame, width=40)
        self.query.pack(side=tk.LEFT, padx=(0, 8))
        self.query.bind("<Return>", lambda e: self._search())
        tk.Button(search_frame, text="Search", width=10, command=self._search).pack(side=tk.LEFT, padx=4)
        tk.Button(search_frame, text="Show all", width=10, command=self._show_all).pack(side=tk.LEFT)

        # Books list
        cols = ("ID", "Title", "Author", "ISBN", "Available")
        self.tree = ttk.Treeview(f, columns=cols, show="headings", height=15)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=100 if c == "ID" else 120)
        sb = ttk.Scrollbar(f, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

        # Double-click to view details
        self.tree.bind("<Double-1>", lambda e: self._view_selected())

        # Borrow button
        btn_frame = tk.Frame(f)
        btn_frame.pack(fill=tk.X, pady=(8, 0))
        tk.Button(btn_frame, text="Request Borrow", width=15, command=self._request_borrow).pack(side=tk.LEFT, padx=4)
        tk.Button(btn_frame, text="View Details", width=12, command=self._view_selected).pack(side=tk.LEFT, padx=4)
        tk.Button(btn_frame, text="Close", width=10, command=self.win.destroy).pack(side=tk.LEFT)

        # Date selection frame
        date_frame = tk.Frame(f)
        date_frame.pack(fill=tk.X, pady=(8, 0))
        
        # Borrow date selection
        borrow_date_frame = tk.Frame(date_frame)
        borrow_date_frame.pack(side=tk.LEFT, padx=(0, 20))
        tk.Label(borrow_date_frame, text="Ngày mượn:").pack(anchor=tk.W)
        self.borrow_date = tk.Entry(borrow_date_frame, width=12)
        self.borrow_date.pack(side=tk.LEFT)
        self.borrow_date.insert(0, datetime.now().strftime("%Y-%m-%d"))
        tk.Button(borrow_date_frame, text="📅", width=3, command=lambda: show_calendar(self.win, self.borrow_date)).pack(side=tk.LEFT, padx=(4, 0))
        
        # Due date selection
        due_date_frame = tk.Frame(date_frame)
        due_date_frame.pack(side=tk.LEFT)
        tk.Label(due_date_frame, text="Ngày trả:").pack(anchor=tk.W)
        self.due_date = tk.Entry(due_date_frame, width=12)
        self.due_date.pack(side=tk.LEFT)
        self.due_date.insert(0, (datetime.now() + timedelta(days=14)).strftime("%Y-%m-%d"))
        tk.Button(due_date_frame, text="📅", width=3, command=lambda: show_calendar(self.win, self.due_date)).pack(side=tk.LEFT, padx=(4, 0))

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
                # book: (id, title, author, isbn, quantity)
                available = book[4] if len(book) > 4 else 0
                self.tree.insert("", tk.END, values=(book[0], book[1], book[2], book[3] if len(book) > 3 else "", available))
        except Exception as e:
            messagebox.showerror("Error", f"Error: {str(e)}", parent=self.win)

    def _view_selected(self):
        selected = self.tree.selection()
        if selected:
            item = self.tree.item(selected[0])
            book_id = item['values'][0]
            ViewBookWindow(self.root, book_id)

    def _request_borrow(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Borrow", "Please select a book to borrow.", parent=self.win)
            return
        
        item = self.tree.item(selected[0])
        book_id = item['values'][0]
        title = item['values'][1]
        available = item['values'][4]

        if available <= 0:
            messagebox.showerror("Borrow", "This book is not available.", parent=self.win)
            return

        try:
            # Get user-selected dates
            borrow_date = self.borrow_date.get().strip()
            due_date = self.due_date.get().strip()
            
            # Validate date format
            try:
                datetime.strptime(borrow_date, "%Y-%m-%d")
                datetime.strptime(due_date, "%Y-%m-%d")
            except ValueError:
                messagebox.showerror("Borrow", "Định dạng ngày không hợp lệ. Vui lòng dùng định dạng YYYY-MM-DD.", parent=self.win)
                return
            
            # Validate date logic
            if datetime.strptime(borrow_date, "%Y-%m-%d") > datetime.strptime(due_date, "%Y-%m-%d"):
                messagebox.showerror("Borrow", "Ngày trả phải sau ngày mượn.", parent=self.win)
                return
            
            success, msg = request_borrow(self.user_id, book_id, borrow_date, due_date)
            if success:
                messagebox.showinfo("Borrow", 
                    f"Borrow request submitted for '{title}'.\n\n"
                    f"📅 Ngày mượn: {borrow_date}\n"
                    f"📅 Ngày trả: {due_date}\n\n"
                    f"{msg}", 
                    parent=self.win)
                self._show_all()  # Refresh list
            else:
                messagebox.showerror("Borrow", msg, parent=self.win)
        except Exception as e:
            messagebox.showerror("Error", f"Error: {str(e)}", parent=self.win)
