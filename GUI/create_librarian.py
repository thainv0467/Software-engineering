"""
Tạo user librarian để test. Chạy 1 lần: python create_librarian.py
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from db.database import init_schema, _conn, _hash

def main():
    init_schema()
    with _conn() as c:
        try:
            c.execute(
                "INSERT INTO users (username, password_hash, email, phone, role) VALUES (?, ?, ?, ?, ?)",
                ("librarian", _hash("lib123"), "", "0987654321", "librarian"),
            )
            print("Created user: librarian / lib123 (role: librarian, phone: 0987654321)")
        except Exception as e:
            if "UNIQUE" in str(e) or "unique" in str(e).lower():
                c.execute(
                    "UPDATE users SET role = 'librarian', password_hash = ?, phone = ? WHERE username = 'librarian'",
                    (_hash("lib123"), "0987654321"),
                )
                print("Updated user: librarian / lib123 (role: librarian, phone: 0987654321)")
            else:
                raise

if __name__ == "__main__":
    main()
