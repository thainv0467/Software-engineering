"""
Chạy app để test GUI.
Từ thư mục gốc: python run.py
"""
import sys
import os

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)

from db.database import init_schema, add_sample_books
import tkinter as tk
from gui.guest_home import GuestHome

if __name__ == "__main__":
    init_schema()
    add_sample_books()

    root = tk.Tk()
    root.title("Library Management System")
    root.geometry("500x400")
    GuestHome(root)
    root.mainloop()