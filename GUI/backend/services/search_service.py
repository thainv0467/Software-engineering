"""Search service."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from db import database as db

def search_books(q=""):
    return db.search_books(q)
