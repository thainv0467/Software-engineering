"""Borrow service."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from db import database as db

def request_borrow(user_id, book_id, borrow_date=None, due_date=None):
    return db.request_borrow(user_id, book_id, borrow_date, due_date)

def return_book(borrow_id):
    return db.return_book(borrow_id)

def get_user_borrows(user_id):
    return db.get_user_borrows(user_id)

def get_pending_borrows():
    return db.get_pending_borrows()

def reject_borrow(borrow_id):
    return db.reject_borrow(borrow_id)

def auto_return_overdue_books():
    return db.auto_return_overdue_books()

def approve_borrow(borrow_id):
    return db.approve_borrow(borrow_id)
