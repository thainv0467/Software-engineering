"""
Return Window - Cửa sổ trả sách
"""
import tkinter as tk
from tkinter import ttk, messagebox
from backend.services.borrow_service import get_user_borrows, return_book


class ReturnWindow:
    def __init__(self, root, user_id):
        self.root = root
        self.user_id = user_id
        self.win = tk.Toplevel(root)
        self.win.title("Return Book")
        self.win.geometry("700x500")
        self.win.transient(root)

        f = tk.Frame(self.win, padx=16, pady=16)
        f.pack(fill=tk.BOTH, expand=True)

        tk.Label(f, text="My Borrowed Books", font=("Arial", 12, "bold")).pack(pady=(0, 8))

        # Borrows list
        cols = ("Borrow ID", "Book Title", "Author", "Borrow Date", "Due Date", "Status")
        self.tree = ttk.Treeview(f, columns=cols, show="headings", height=15)
        for c in cols:
            self.tree.heading(c, text=c)
            self.tree.column(c, width=80 if c == "Borrow ID" else 110)
        sb = ttk.Scrollbar(f, orient=tk.VERTICAL, command=self.tree.yview)
        self.tree.configure(yscrollcommand=sb.set)

        self.tree.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
        sb.pack(side=tk.RIGHT, fill=tk.Y)

        # Buttons
        btn_frame = tk.Frame(f)
        btn_frame.pack(fill=tk.X, pady=(8, 0))
        tk.Button(btn_frame, text="Return Selected", width=15, command=self._return_book).pack(side=tk.LEFT, padx=4)
        tk.Button(btn_frame, text="Refresh", width=10, command=self._refresh).pack(side=tk.LEFT, padx=4)
        tk.Button(btn_frame, text="Close", width=10, command=self.win.destroy).pack(side=tk.LEFT)

        self._refresh()

    def _refresh(self):
        """Load danh sách sách đã mượn"""
        for i in self.tree.get_children():
            self.tree.delete(i)
        try:
            borrows = get_user_borrows(self.user_id)
            for borrow in borrows:
                # borrow: (borrow_id, book_title, author, borrow_date, due_date, status)
                # Handle old records without due_date
                if len(borrow) == 5:  # Old format without due_date
                    borrow_id, title, author, borrow_date, status = borrow
                    due_date = "N/A"
                else:  # New format with due_date
                    borrow_id, title, author, borrow_date, due_date, status = borrow
                
                self.tree.insert("", tk.END, values=(borrow_id, title, author, borrow_date, due_date, status))
        except Exception as e:
            messagebox.showerror("Error", f"Error: {str(e)}", parent=self.win)

    def _return_book(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Return", "Please select a book to return.", parent=self.win)
            return
        
        item = self.tree.item(selected[0])
        borrow_id = item['values'][0]
        title = item['values'][1]
        status = item['values'][5] if len(item['values']) > 5 else ""

        if status and "returned" in status.lower():
            messagebox.showinfo("Return", "This book has already been returned.", parent=self.win)
            return

        try:
            success, msg = return_book(borrow_id)
            if success:
                messagebox.showinfo("Return", f"Book '{title}' returned successfully.\n{msg}", parent=self.win)
                self._refresh()
            else:
                messagebox.showerror("Return", msg, parent=self.win)
        except Exception as e:
            messagebox.showerror("Error", f"Error: {str(e)}", parent=self.win)
