"""Book service."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from db import database as db

def get_all_books():
    return db.get_all_books()

def get_book_by_id(bid):
    return db.get_book_by_id(bid)

def add_book(title, author, isbn="", qty=1):
    return db.add_book(title, author, isbn, qty)

def update_book(bid, title, author, isbn="", qty=0):
    return db.update_book(bid, title, author, isbn, qty)

def delete_book(bid):
    return db.delete_book(bid)
