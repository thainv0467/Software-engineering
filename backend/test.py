"""
Example test file to demonstrate Library Management System functionality
Run this file to test all major features
"""

from backend.database import db
from backend.services.user_service import UserService
from backend.services.book_service import BookService
from backend.services.search_service import SearchService
from backend.services.borrow_service import BorrowService


def print_result(title, result):
    """Helper function to print results"""
    print(f"\n{'=' * 60}")
    print(f"{title}")
    print(f"{'=' * 60}")
    print(result)


def test_user_operations():
    """Test user-related operations"""
    print("\n" + "=" * 60)
    print("TESTING USER OPERATIONS")
    print("=" * 60)

    # Test 1: Register new user
    print("\n1. Register new user:")
    result = UserService.register_user(
        full_name="Test User",
        email="testuser@example.com",
        phone_number="0905555555",
        password="testpass123"
    )
    print_result("Registration Result", result)

    # Test 2: Login with correct credentials
    print("\n2. Login with correct credentials:")
    result = UserService.login("reader1@example.com", "password123")
    print_result("Login Result", result)

    # Test 3: Login with wrong credentials
    print("\n3. Login with wrong password:")
    result = UserService.login("reader1@example.com", "wrongpassword")
    print_result("Login Failed Result", result)

    # Test 4: Get user by ID
    print("\n4. Get user by ID:")
    user = UserService.get_user_by_id("1")
    if user:
        print_result("User Info", user.to_dict())


def test_book_operations():
    """Test book-related operations"""
    print("\n" + "=" * 60)
    print("TESTING BOOK OPERATIONS")
    print("=" * 60)

    # Test 1: Add new book
    print("\n1. Add new book:")
    result = BookService.add_book(
        title="Test Book",
        author="Test Author",
        category="Programming",
        isbn="9999999999999",
        total_quantity=3,
        location="TEST-01",
        description="This is a test book"
    )
    print_result("Add Book Result", result)

    # Test 2: Get all books
    print("\n2. Get all books (first page):")
    books_data = BookService.get_all_books(page=1, per_page=5)
    print(f"Total books: {books_data['total']}")
    print(f"Page: {books_data['page']}/{books_data['total_pages']}")
    for book in books_data['books']:
        print(f"  - {book.title} by {book.author} (Available: {book.available_quantity})")

    # Test 3: Get available books
    print("\n3. Get available books:")
    available_books = BookService.get_available_books()
    print(f"Available books count: {len(available_books)}")

    # Test 4: Update book
    print("\n4. Update book quantity:")
    result = BookService.update_book(book_id="1", total_quantity=10)
    print_result("Update Result", result)


def test_search_operations():
    """Test search-related operations"""
    print("\n" + "=" * 60)
    print("TESTING SEARCH OPERATIONS")
    print("=" * 60)

    # Test 1: Search by keyword
    print("\n1. Search books with keyword 'Python':")
    results = SearchService.search_books(keyword="Python", page=1, per_page=5)
    print(f"Found {results['total']} books")
    for book in results['books']:
        print(f"  - {book.title} by {book.author}")

    # Test 2: Search by author
    print("\n2. Search by author 'Martin':")
    books = SearchService.search_by_author("Martin")
    print(f"Found {len(books)} books")
    for book in books:
        print(f"  - {book.title}")

    # Test 3: Browse by category
    print("\n3. Browse 'Programming' category:")
    results = SearchService.browse_books_by_category("Programming", page=1)
    print(f"Found {results['total']} books in Programming")

    # Test 4: Get book details
    print("\n4. Get detailed info of book ID 1:")
    details = SearchService.get_book_details("1")
    if details:
        print_result("Book Details", details)


def test_borrow_operations():
    """Test borrow-related operations"""
    print("\n" + "=" * 60)
    print("TESTING BORROW OPERATIONS")
    print("=" * 60)

    # Test 1: Create borrow request
    print("\n1. Reader 1 borrows book 5:")
    result = BorrowService.create_borrow_request(reader_id="1", book_id="5")
    print_result("Borrow Request Result", result)

    # Test 2: Get pending requests
    print("\n2. Get all pending requests:")
    pending = BorrowService.get_pending_requests()
    print(f"Pending requests: {len(pending)}")
    for record in pending:
        print(f"  - {record['reader_name']} wants to borrow '{record['book_title']}'")

    # Test 3: Approve borrow request
    if pending:
        print("\n3. Librarian approves first pending request:")
        first_record = pending[0]
        result = BorrowService.approve_borrow_request(
            record_id=first_record['record_id'],
            librarian_id="3"
        )
        print_result("Approve Result", result)

    # Test 4: Get reader's borrowed books
    print("\n4. Get Reader 1's borrowed books:")
    borrowed = BorrowService.get_reader_borrowed_books(reader_id="1")
    print(f"Currently borrowed: {len(borrowed)} books")
    for record in borrowed:
        print(f"  - {record['title']} (Due: {record['due_date']})")

    # Test 5: Return book
    print("\n5. Return first borrowed book:")
    if borrowed:
        result = BorrowService.return_book(record_id=borrowed[0]['record_id'])
        print_result("Return Result", result)

    # Test 6: Check overdue books
    print("\n6. Check overdue books:")
    overdue = BorrowService.get_overdue_books()
    print(f"Overdue books: {len(overdue)}")
    for record in overdue:
        print(f"  - {record['reader_name']}: {record['book_title']} (Due: {record['due_date']})")


def main():
    """Main test function"""
    print("\n" + "=" * 60)
    print("LIBRARY MANAGEMENT SYSTEM - BACKEND TEST")
    print("=" * 60)

    try:
        # Connect to database
        print("\nConnecting to database...")
        db.connect()
        print("✓ Database connected successfully!")

        # Run tests
        test_user_operations()
        test_book_operations()
        test_search_operations()
        test_borrow_operations()

        print("\n" + "=" * 60)
        print("ALL TESTS COMPLETED!")
        print("=" * 60)

    except Exception as e:
        print(f"\n❌ Error occurred: {e}")
        import traceback
        traceback.print_exc()

    finally:
        # Disconnect from database
        print("\nDisconnecting from database...")
        db.disconnect()
        print("✓ Database disconnected!")


if __name__ == "__main__":
    main()