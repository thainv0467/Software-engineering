"""
Calendar helper for date selection
"""
import tkinter as tk
from tkinter import simpledialog, messagebox
from datetime import datetime

def show_calendar(parent, entry_widget):
    """Show calendar popup for date selection"""
    try:
        from tkcalendar import Calendar
    except ImportError:
        # Fallback: simple date input dialog
        date_str = simpledialog.askstring("Chọn ngày", "Nhập ngày (YYYY-MM-DD):", parent=parent)
        if date_str:
            try:
                datetime.strptime(date_str, "%Y-%m-%d")
                entry_widget.delete(0, tk.END)
                entry_widget.insert(0, date_str)
            except ValueError:
                messagebox.showerror("Lỗi", "Định dạng ngày không hợp lệ. Vui lòng dùng YYYY-MM-DD.", parent=parent)
        return
    
    # Create calendar popup
    cal_win = tk.Toplevel(parent)
    cal_win.title("Chọn ngày")
    cal_win.geometry("250x200")
    cal_win.transient(parent)
    cal_win.grab_set()
    
    # Get current date from entry
    current_date = entry_widget.get()
    try:
        year, month, day = map(int, current_date.split('-'))
    except:
        today = datetime.now()
        year, month, day = today.year, today.month, today.day
    
    cal = Calendar(cal_win, selectmode='day', year=year, month=month, day=day)
    cal.pack(padx=10, pady=10)
    
    def select_date():
        selected_date = cal.get_date()
        # Convert from calendar format to YYYY-MM-DD
        date_obj = datetime.strptime(selected_date, "%m/%d/%y")
        formatted_date = date_obj.strftime("%Y-%m-%d")
        entry_widget.delete(0, tk.END)
        entry_widget.insert(0, formatted_date)
        cal_win.destroy()
    
    tk.Button(cal_win, text="Chọn", command=select_date).pack(pady=5)
