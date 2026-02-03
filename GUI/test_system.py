#!/usr/bin/env python3
"""
Test script to verify Library Management System against specifications.
Tests all 7 features and their error cases.
"""
import sys
import os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from db.database import (
    init_schema, add_sample_books, login_user, register_user,
    search_books, request_borrow, approve_borrow, reject_borrow,
    return_book, add_book, update_book, delete_book, get_all_books,
    get_book_by_id, get_user_borrows, get_pending_borrows, _conn, _hash
)

def print_test_header(test_name):
    print(f"\n{'='*60}")
    print(f"TESTING: {test_name}")
    print('='*60)

def print_result(test_case, expected, actual, passed):
    status = "[PASS]" if passed else "[FAIL]"
    print(f"{status} | {test_case}")
    if not passed:
        print(f"    Expected: {expected}")
        print(f"    Actual: {actual}")

def test_login():
    print_test_header("1. LOGIN")
    
    # Setup test users
    with _conn() as c:
        c.execute("DELETE FROM users WHERE username IN ('testreader', 'testlibrarian')")
        c.execute("INSERT INTO users (username, password_hash, email, phone, role) VALUES (?, ?, ?, ?, ?)",
                 ('testreader', _hash('pass123'), 'reader@test.com', '0912345678', 'reader'))
        c.execute("INSERT INTO users (username, password_hash, email, phone, role) VALUES (?, ?, ?, ?, ?)",
                 ('testlibrarian', _hash('admin123'), 'lib@test.com', '0987654321', 'librarian'))
    
    # Test cases
    test_cases = [
        # Valid login
        ("Valid reader login", ('testreader', 'pass123'), True),
        ("Valid librarian login", ('testlibrarian', 'admin123'), True),
        
        # Invalid cases
        ("Wrong password", ('testreader', 'wrongpass'), False),
        ("Wrong email/username", ('nonexistent', 'pass123'), False),
        ("Empty username", ('', 'pass123'), False),
        ("Empty password", ('testreader', ''), False),
    ]
    
    for test_name, (username, password), should_succeed in test_cases:
        success, result = login_user(username, password)
        expected = should_succeed
        actual = success
        print_result(test_name, expected, actual, expected == actual)
        
        if should_succeed and success:
            user_data, role = result
            print(f"    User: {user_data['username']}, Role: {role}")

def test_register():
    print_test_header("2. REGISTER ACCOUNT")
    
    # Clean up test users
    with _conn() as c:
        c.execute("DELETE FROM users WHERE username IN ('newuser', 'newuser2', 'testemail', 'testuser', 'emptyuser', 'dupuser')")
    
    test_cases = [
        # Valid registration
        ("Valid registration", ('newuser', 'pass123', 'new@test.com', '0911111111'), True),
        ("Valid registration without email", ('newuser2', 'pass123', '', '0922222222'), True),
        
        # Invalid cases
        ("Duplicate username", ('testreader', 'pass123', 'test@test.com', '0933333333'), False),
        ("Empty username", ('', 'pass123', 'empty@test.com', '0944444444'), False),
        ("Empty password", ('testuser', '', 'nopass@test.com', '0955555555'), False),
    ]
    
    for test_name, (username, password, email, phone), should_succeed in test_cases:
        success, result = register_user(username, password, email, phone)
        expected = should_succeed
        actual = success
        print_result(test_name, expected, actual, expected == actual)
        if not success:
            print(f"    Error: {result}")

def test_search_browse():
    print_test_header("3. SEARCH / BROWSE BOOK")
    
    # Add test books
    with _conn() as c:
        c.execute("DELETE FROM books WHERE title LIKE 'Test%'")
        c.execute("INSERT INTO books (title, author, isbn, quantity) VALUES (?, ?, ?, ?)",
                 ('Test Python Book', 'Test Author', '111-222-333', 2))
        c.execute("INSERT INTO books (title, author, isbn, quantity) VALUES (?, ?, ?, ?)",
                 ('Test Java Guide', 'Another Author', '444-555-666', 1))
    
    test_cases = [
        ("Search by title", 'Python', True),
        ("Search by author", 'Test Author', True),
        ("Search by category (ISBN)", '111-222-333', True),
        ("Empty keyword (show all)", '', True),
        ("No results", 'NonexistentBook', True),  # Should return empty list, not error
    ]
    
    for test_name, keyword, should_work in test_cases:
        try:
            results = search_books(keyword)
            success = True
            print_result(test_name, "Should work", success, should_work == success)
            print(f"    Found {len(results)} results")
        except Exception as e:
            success = False
            print_result(test_name, "Should work", success, should_work == success)
            print(f"    Error: {e}")

def test_borrow_book():
    print_test_header("4. BORROW BOOK")
    
    # Get test user and book IDs
    with _conn() as c:
        user_id = c.execute("SELECT id FROM users WHERE username = 'testreader'").fetchone()[0]
        book_id = c.execute("SELECT id FROM books WHERE title = 'Test Python Book'").fetchone()[0]
        
        # Clean up existing borrow records
        c.execute("DELETE FROM borrow_records WHERE user_id = ? AND book_id = ?", (user_id, book_id))
    
    test_cases = [
        ("Valid borrow request", (user_id, book_id), True),
        ("Borrow same book again", (user_id, book_id), True),  # Should create another pending request
    ]
    
    for test_name, (uid, bid), should_succeed in test_cases:
        success, result = request_borrow(uid, bid)
        expected = should_succeed
        actual = success
        print_result(test_name, expected, actual, expected == actual)
        print(f"    Message: {result}")
    
    # Test error cases
    with _conn() as c:
        # Create a book with 0 quantity
        cursor = c.execute("INSERT INTO books (title, author, isbn, quantity) VALUES (?, ?, ?, ?)",
                 ('Out of Stock Book', 'Test Author', '999-888-777', 0))
        zero_stock_book_id = cursor.lastrowid
    
    error_cases = [
        ("Borrow out of stock book", (user_id, zero_stock_book_id), False),
        ("Invalid book ID", (user_id, 99999), False),
        ("Invalid user ID", (99999, book_id), False),
    ]
    
    for test_name, (uid, bid), should_succeed in error_cases:
        success, result = request_borrow(uid, bid)
        expected = should_succeed
        actual = success
        print_result(test_name, expected, actual, expected == actual)
        print(f"    Message: {result}")

def test_approve_reject():
    print_test_header("5. APPROVE / REJECT BORROW (LIBRARIAN)")
    
    # Get pending borrow request
    with _conn() as c:
        pending = c.execute("""
            SELECT br.id, br.user_id, br.book_id 
            FROM borrow_records br 
            WHERE br.status = 'pending' 
            LIMIT 1
        """).fetchone()
        
        if not pending:
            print("[ERROR] No pending borrow requests found")
            return
        
        borrow_id, user_id, book_id = pending
    
    # Test approve
    success, result = approve_borrow(borrow_id)
    print_result("Approve valid request", True, success, success)
    print(f"    Message: {result}")
    
    # Verify quantity decreased only if approval succeeded
    if success:
        with _conn() as c:
            book = c.execute("SELECT quantity FROM books WHERE id = ?", (book_id,)).fetchone()
            if book:
                print(f"    Book quantity after approval: {book[0]}")
            else:
                print(f"    Book not found after approval")
    
    # Test error cases
    error_cases = [
        ("Approve same request again", borrow_id, False),
        ("Approve non-existent request", 99999, False),
    ]
    
    for test_name, bid, should_succeed in error_cases:
        success, result = approve_borrow(bid)
        print_result(test_name, should_succeed, success, success == should_succeed)
        print(f"    Message: {result}")
    
    # Create another pending request for rejection test
    with _conn() as c:
        cursor = c.execute("INSERT INTO borrow_records (user_id, book_id, status) VALUES (?, ?, 'pending')", 
                 (user_id, book_id))
        reject_borrow_id = cursor.lastrowid
    
    # Test reject
    success, result = reject_borrow(reject_borrow_id)
    print_result("Reject valid request", True, success, success)
    print(f"    Message: {result}")
    
    # Verify quantity NOT changed for rejection
    with _conn() as c:
        book = c.execute("SELECT quantity FROM books WHERE id = ?", (book_id,)).fetchone()
        if book:
            print(f"    Book quantity after rejection: {book[0]}")
        else:
            print(f"    Book not found after rejection")

def test_return_book():
    print_test_header("6. RETURN BOOK")
    
    # Get approved borrow record
    with _conn() as c:
        approved = c.execute("""
            SELECT br.id, br.book_id 
            FROM borrow_records br 
            WHERE br.status = 'approved' 
            LIMIT 1
        """).fetchone()
        
        if not approved:
            print("[ERROR] No approved borrow records found")
            return
        
        borrow_id, book_id = approved
        original_quantity = c.execute("SELECT quantity FROM books WHERE id = ?", (book_id,)).fetchone()[0]
    
    # Test valid return
    success, result = return_book(borrow_id)
    print_result("Return approved book", True, success, success)
    print(f"    Message: {result}")
    
    # Verify quantity increased
    with _conn() as c:
        new_quantity = c.execute("SELECT quantity FROM books WHERE id = ?", (book_id,)).fetchone()[0]
        print(f"    Book quantity before: {original_quantity}, after: {new_quantity}")
    
    # Test error cases
    error_cases = [
        ("Return same book again", borrow_id, False),
        ("Return non-existent borrow", 99999, False),
    ]
    
    for test_name, bid, should_succeed in error_cases:
        success, result = return_book(bid)
        print_result(test_name, should_succeed, success, success == should_succeed)
        print(f"    Message: {result}")

def test_manage_book():
    print_test_header("7. MANAGE BOOK (LIBRARIAN)")
    
    # Test add book
    success, result = add_book("Test Management Book", "Management Author", "123-456-789", 3)
    print_result("Add valid book", True, success, success)
    print(f"    Message: {result}")
    
    if success:
        with _conn() as c:
            new_book_id = c.execute("SELECT last_insert_rowid()").fetchone()[0]
            
            # Test update book
            success, result = update_book(new_book_id, "Updated Book Title", "Updated Author", "999-888-777", 5)
            print_result("Update valid book", True, success, success)
            print(f"    Message: {result}")
            
            # Test delete book
            success, result = delete_book(new_book_id)
            print_result("Delete valid book", True, success, success)
            print(f"    Message: {result}")
    
    # Test error cases
    error_cases = [
        ("Add book without title", ("", "Author", "123", 1), False),
        ("Add book without author", ("Title", "", "123", 1), False),
        ("Update non-existent book", (99999, "Title", "Author", "123", 1), False),
        ("Delete non-existent book", (99999,), False),
    ]
    
    for test_name, params, should_succeed in error_cases:
        if "Add" in test_name:
            success, result = add_book(*params)
        elif "Update" in test_name:
            success, result = update_book(*params)
        else:
            success, result = delete_book(*params)
        
        print_result(test_name, should_succeed, success, success == should_succeed)
        print(f"    Message: {result}")

def main():
    print("Library Management System - Comprehensive Testing")
    print("Testing against specifications...")
    
    # Initialize database
    init_schema()
    add_sample_books()
    
    # Run all tests
    test_login()
    test_register()
    test_search_browse()
    test_borrow_book()
    test_approve_reject()
    test_return_book()
    test_manage_book()
    
    print(f"\n{'='*60}")
    print("TESTING COMPLETED")
    print('='*60)

if __name__ == "__main__":
    main()
