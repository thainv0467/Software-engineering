"""
Approve Window - Cửa sổ duyệt yêu cầu mượn sách (cho Librarian)
"""
import tkinter as tk
from tkinter import ttk, messagebox
from backend.services.borrow_service import get_pending_borrows, approve_borrow, reject_borrow


class ApproveWindow:
    def __init__(self, root):
        self.root = root
        self.win = tk.Toplevel(root)
        self.win.title("Approve Borrow Requests")
        self.win.geometry("800x500")
        self.win.transient(root)

        f = tk.Frame(self.win, padx=16, pady=16)
        f.pack(fill=tk.BOTH, expand=True)

        tk.Label(f, text="Pending Borrow Requests", font=("Arial", 12, "bold")).pack(pady=(0, 8))

        # Requests list
        cols = ("Borrow ID", "User", "Book Title", "Request Date", "Due Date", "Status")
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
        tk.Button(btn_frame, text="Approve", width=12, command=self._approve).pack(side=tk.LEFT, padx=4)
        tk.Button(btn_frame, text="Reject", width=12, command=self._reject).pack(side=tk.LEFT, padx=4)
        tk.Button(btn_frame, text="Refresh", width=10, command=self._refresh).pack(side=tk.LEFT, padx=4)
        tk.Button(btn_frame, text="Close", width=10, command=self.win.destroy).pack(side=tk.LEFT)

        self._refresh()

    def _refresh(self):
        """Load danh sách yêu cầu đang chờ"""
        for i in self.tree.get_children():
            self.tree.delete(i)
        try:
            requests = get_pending_borrows()
            for req in requests:
                # req: (borrow_id, username, book_title, request_date, due_date, status)
                # Handle old records without due_date
                if len(req) == 5:  # Old format without due_date
                    borrow_id, username, title, request_date, status = req
                    due_date = "N/A"
                else:  # New format with due_date
                    borrow_id, username, title, request_date, due_date, status = req
                
                self.tree.insert("", tk.END, values=(borrow_id, username, title, request_date, due_date, status))
        except Exception as e:
            messagebox.showerror("Error", f"Error: {str(e)}", parent=self.win)

    def _approve(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Approve", "Please select a request to approve.", parent=self.win)
            return
        
        item = self.tree.item(selected[0])
        borrow_id = item['values'][0]
        title = item['values'][2]

        try:
            success, msg = approve_borrow(borrow_id)
            if success:
                messagebox.showinfo("Approve", f"Request for '{title}' approved.\n{msg}", parent=self.win)
                self._refresh()
            else:
                messagebox.showerror("Approve", msg, parent=self.win)
        except Exception as e:
            messagebox.showerror("Error", f"Error: {str(e)}", parent=self.win)

    def _reject(self):
        selected = self.tree.selection()
        if not selected:
            messagebox.showwarning("Reject", "Please select a request to reject.", parent=self.win)
            return
        
        item = self.tree.item(selected[0])
        borrow_id = item['values'][0]
        title = item['values'][2]

        try:
            success, msg = reject_borrow(borrow_id)
            if success:
                messagebox.showinfo("Reject", f"Request for '{title}' rejected.\n{msg}", parent=self.win)
                self._refresh()
            else:
                messagebox.showerror("Reject", msg, parent=self.win)
        except Exception as e:
            messagebox.showerror("Error", f"Error: {str(e)}", parent=self.win)
