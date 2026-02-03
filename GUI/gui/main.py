"""
Library Management System – GUI Entry Point (Người B)
Run: python gui/main.py
"""
import tkinter as tk
import sys
import os

# Add project root to path
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from gui.guest_home import GuestHome

if __name__ == "__main__":
    root = tk.Tk()
    root.title("Library Management System")
    root.geometry("500x400")

    GuestHome(root)

    root.mainloop()
