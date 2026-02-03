"""
Database layer – dùng cho GUI test (người A sẽ thay bằng backend thật).
"""
import sqlite3
import hashlib
import os

DB_PATH = os.path.join(os.path.dirname(os.path.dirname(__file__)), "library.db")


def _hash(pw: str) -> str:
    return hashlib.sha256(pw.encode("utf-8")).hexdigest()


def _conn():
    return sqlite3.connect(DB_PATH)


def init_schema():
    with _conn() as c:
        c.executescript("""
            CREATE TABLE IF NOT EXISTS users (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                username TEXT UNIQUE NOT NULL,
                password_hash TEXT NOT NULL,
                email TEXT,
                phone TEXT,
                role TEXT NOT NULL DEFAULT 'reader',
                created_at TEXT DEFAULT (datetime('now'))
            );
            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                title TEXT NOT NULL,
                author TEXT NOT NULL,
                isbn TEXT,
                quantity INTEGER NOT NULL DEFAULT 1,
                created_at TEXT DEFAULT (datetime('now'))
            );
            CREATE TABLE IF NOT EXISTS borrow_records (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                user_id INTEGER NOT NULL,
                book_id INTEGER NOT NULL,
                borrowed_at TEXT DEFAULT (datetime('now')),
                due_date TEXT,
                returned_at TEXT,
                status TEXT NOT NULL DEFAULT 'pending',
                FOREIGN KEY (user_id) REFERENCES users(id),
                FOREIGN KEY (book_id) REFERENCES books(id)
            );
        """)
    try:
        with _conn() as c:
            c.execute("ALTER TABLE users ADD COLUMN role TEXT NOT NULL DEFAULT 'reader'")
    except sqlite3.OperationalError:
        pass
    try:
        with _conn() as c:
            c.execute("ALTER TABLE users ADD COLUMN phone TEXT")
    except sqlite3.OperationalError:
        pass
    try:
        with _conn() as c:
            c.execute("ALTER TABLE borrow_records ADD COLUMN due_date TEXT")
    except sqlite3.OperationalError:
        pass


def add_sample_books():
    with _conn() as c:
        if c.execute("SELECT COUNT(*) FROM books").fetchone()[0] == 0:
            c.executemany(
                "INSERT INTO books (title, author, isbn, quantity) VALUES (?, ?, ?, ?)",
                [
                    ("Python Programming", "John Smith", "978-0123456789", 3),
                    ("Database Design", "Jane Doe", "978-0123456790", 2),
                    ("Software Testing", "Alice Brown", "978-0123456791", 1),
                ],
            )


def login_user(username: str, password: str):
    h = _hash(password)
    with _conn() as c:
        r = c.execute(
            "SELECT id, username, COALESCE(role, 'reader') FROM users WHERE username = ? AND password_hash = ?",
            (username.strip(), h),
        ).fetchone()
    if r:
        return True, ({"id": r[0], "username": r[1]}, r[2] or "reader")
    return False, "Invalid username or password."


def login_by_phone(phone: str, password: str):
    h = _hash(password)
    with _conn() as c:
        r = c.execute(
            "SELECT id, username, COALESCE(role, 'reader') FROM users WHERE phone = ? AND password_hash = ?",
            (phone.strip(), h),
        ).fetchone()
    if r:
        return True, ({"id": r[0], "username": r[1]}, r[2] or "reader")
    return False, "Invalid phone number or password."


def register_user(username: str, password: str, email: str = "", phone: str = ""):
    if not username.strip():
        return False, "Username is required."
    if not password:
        return False, "Password is required."
    if not phone.strip():
        return False, "Phone number is required."
    if not phone.strip().isdigit() or len(phone.strip()) < 10:
        return False, "Invalid phone number format."
    try:
        with _conn() as c:
            c.execute(
                "INSERT INTO users (username, password_hash, email, phone, role) VALUES (?, ?, ?, ?, ?)",
                (username.strip(), _hash(password), (email or "").strip(), phone.strip(), "reader"),
            )
        return True, "Registration successful."
    except sqlite3.IntegrityError:
        return False, "Username already exists."


def change_password(user_id: int, old_pw: str, new_pw: str):
    if not new_pw:
        return False, "New password is required."
    with _conn() as c:
        if not c.execute("SELECT 1 FROM users WHERE id = ? AND password_hash = ?", (user_id, _hash(old_pw))).fetchone():
            return False, "Current password is incorrect."
        c.execute("UPDATE users SET password_hash = ? WHERE id = ?", (_hash(new_pw), user_id))
    return True, "Password updated successfully."


def search_books(q: str = ""):
    with _conn() as c:
        if not (q or q.strip()):
            return c.execute("SELECT id, title, author, isbn, quantity FROM books ORDER BY title").fetchall()
        x = f"%{q.strip()}%"
        return c.execute(
            "SELECT id, title, author, isbn, quantity FROM books WHERE title LIKE ? OR author LIKE ? OR isbn LIKE ? ORDER BY title",
            (x, x, x),
        ).fetchall()


def get_book_by_id(bid: int):
    with _conn() as c:
        return c.execute("SELECT id, title, author, isbn, quantity FROM books WHERE id = ?", (bid,)).fetchone()


def get_all_books():
    with _conn() as c:
        return c.execute("SELECT id, title, author, isbn, quantity FROM books ORDER BY title").fetchall()


def add_book(title: str, author: str, isbn: str = "", qty: int = 1):
    if not title.strip() or not author.strip():
        return False, "Title and author are required."
    with _conn() as c:
        c.execute("INSERT INTO books (title, author, isbn, quantity) VALUES (?, ?, ?, ?)",
                  (title.strip(), author.strip(), (isbn or "").strip(), max(0, qty)))
    return True, "Book added successfully."


def update_book(bid: int, title: str, author: str, isbn: str = "", qty: int = 0):
    if not title.strip() or not author.strip():
        return False, "Title and author are required."
    with _conn() as c:
        cursor = c.execute("UPDATE books SET title=?, author=?, isbn=?, quantity=? WHERE id=?",
                  (title.strip(), author.strip(), (isbn or "").strip(), max(0, qty), bid))
        if cursor.rowcount == 0:
            return False, "Book not found."
    return True, "Book updated successfully."


def delete_book(bid: int):
    with _conn() as c:
        cursor = c.execute("DELETE FROM books WHERE id = ?", (bid,))
        if cursor.rowcount == 0:
            return False, "Book not found."
    return True, "Book deleted successfully."


def request_borrow(user_id: int, book_id: int, borrow_date: str = None, due_date: str = None):
    with _conn() as c:
        # Check if user exists
        user_result = c.execute("SELECT id FROM users WHERE id = ?", (user_id,)).fetchone()
        if not user_result:
            return False, "User not found."
            
        # Check if book exists and has quantity
        book_result = c.execute("SELECT quantity FROM books WHERE id = ?", (book_id,)).fetchone()
        if not book_result or book_result[0] <= 0:
            return False, "Book not available."
            
        # Use provided dates or defaults
        if not borrow_date:
            borrow_date = "date('now')"
        else:
            borrow_date = f"'{borrow_date}'"
            
        if not due_date:
            due_date = "date('now', '+14 days')"
        else:
            due_date = f"'{due_date}'"
            
        c.execute(f"INSERT INTO borrow_records (user_id, book_id, status, borrowed_at, due_date) VALUES (?, ?, 'pending', {borrow_date}, {due_date})", (user_id, book_id))
    return True, "Borrow request submitted. Wait for librarian approval."


def get_user_borrows(user_id: int):
    with _conn() as c:
        return c.execute(
            "SELECT br.id, b.title, b.author, br.borrowed_at, br.due_date, br.status FROM borrow_records br JOIN books b ON br.book_id = b.id WHERE br.user_id = ? ORDER BY br.borrowed_at DESC",
            (user_id,),
        ).fetchall()


def get_pending_borrows():
    with _conn() as c:
        return c.execute(
            "SELECT br.id, u.username, b.title, br.borrowed_at, br.due_date, br.status FROM borrow_records br JOIN books b ON br.book_id = b.id JOIN users u ON br.user_id = u.id WHERE br.status = 'pending' ORDER BY br.borrowed_at"
        ).fetchall()


def approve_borrow(borrow_id: int):
    with _conn() as c:
        r = c.execute("SELECT book_id FROM borrow_records WHERE id = ? AND status = 'pending'", (borrow_id,)).fetchone()
        if not r:
            return False, "Request not found or already processed."
        bid = r[0]
        
        # Check if book still exists and has quantity
        book_result = c.execute("SELECT quantity FROM books WHERE id = ?", (bid,)).fetchone()
        if not book_result:
            return False, "Book not found."
        if book_result[0] <= 0:
            return False, "Book no longer available."
            
        c.execute("UPDATE borrow_records SET status = 'approved' WHERE id = ?", (borrow_id,))
        c.execute("UPDATE books SET quantity = quantity - 1 WHERE id = ?", (bid,))
    return True, "Borrow approved."


def reject_borrow(borrow_id: int):
    with _conn() as c:
        n = c.execute("UPDATE borrow_records SET status = 'rejected' WHERE id = ? AND status = 'pending'", (borrow_id,)).rowcount
        if n == 0:
            return False, "Request not found or already processed."
    return True, "Borrow rejected."


def auto_return_overdue_books():
    """Automatically return books that are past due date"""
    with _conn() as c:
        # Find approved books past due date
        overdue = c.execute("""\
            SELECT id, book_id FROM borrow_records 
            WHERE status = 'approved' 
            AND due_date < date('now')
        """).fetchall()
        
        returned_count = 0
        for borrow_id, book_id in overdue:
            # Update borrow record
            c.execute("""\
                UPDATE borrow_records 
                SET status = 'returned', returned_at = datetime('now') 
                WHERE id = ?
            """, (borrow_id,))
            
            # Increase book quantity
            c.execute("UPDATE books SET quantity = quantity + 1 WHERE id = ?", (book_id,))
            returned_count += 1
            
        return returned_count


def return_book(borrow_id: int):
    with _conn() as c:
        r = c.execute("SELECT book_id FROM borrow_records WHERE id = ? AND status = 'approved'", (borrow_id,)).fetchone()
        if not r:
            return False, "Borrow not found or not approved."
        c.execute("UPDATE borrow_records SET status = 'returned', returned_at = datetime('now') WHERE id = ?", (borrow_id,))
        c.execute("UPDATE books SET quantity = quantity + 1 WHERE id = ?", (r[0]))
    return True, "Book returned successfully."
