"""User service – dùng db cho GUI test."""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__)))))
from db import database as db

def login_user(u, p):
    return db.login_user(u, p)

def login_by_phone(phone, p):
    return db.login_by_phone(phone, p)

def register_user(u, p, e="", phone=""):
    return db.register_user(u, p, e, phone)

def change_password(uid, old_pw, new_pw):
    return db.change_password(uid, old_pw, new_pw)
