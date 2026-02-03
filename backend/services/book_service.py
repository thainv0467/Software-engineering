from backend.database import db
from backend.models.book import Book


class BookService:
    @staticmethod
    def add_book(title, author, category, isbn=None, publisher=None,
                 publication_year=None, total_quantity=1, location=None, description=None):
        """Add a new book to the library"""
        if not all([title, author, category]):
            return {'success': False, 'message': 'Title, author, and category are required'}

        if total_quantity < 1:
            return {'success': False, 'message': 'Total quantity must be at least 1'}

        # Check if ISBN already exists
        if isbn:
            existing_book = BookService.get_book_by_isbn(isbn)
            if existing_book:
                return {'success': False, 'message': 'Book with this ISBN already exists'}

        query = """
            INSERT INTO book (title, author, isbn, category, publisher, publication_year,
                            total_quantity, available_quantity, location, description)
            VALUES (%s, %s, %s, %s, %s, %s, %s, %s, %s, %s)
        """

        try:
            book_id = db.execute_query(query, (
                title, author, isbn, category, publisher, publication_year,
                total_quantity, total_quantity, location, description
            ))
            return {
                'success': True,
                'message': 'Book added successfully',
                'book_id': book_id
            }
        except Exception as e:
            return {'success': False, 'message': f'Failed to add book: {str(e)}'}

    @staticmethod
    def update_book(book_id, title=None, author=None, isbn=None, category=None,
                    publisher=None, publication_year=None, total_quantity=None,
                    available_quantity=None, location=None, description=None):
        """Update book information"""
        # Check if book exists
        book = BookService.get_book_by_id(book_id)
        if not book:
            return {'success': False, 'message': 'Book not found'}

        updates = []
        params = []

        if title:
            updates.append("title = %s")
            params.append(title)
        if author:
            updates.append("author = %s")
            params.append(author)
        if isbn:
            updates.append("isbn = %s")
            params.append(isbn)
        if category:
            updates.append("category = %s")
            params.append(category)
        if publisher:
            updates.append("publisher = %s")
            params.append(publisher)
        if publication_year:
            updates.append("publication_year = %s")
            params.append(publication_year)
        if total_quantity is not None:
            if total_quantity < book.available_quantity:
                return {'success': False, 'message': 'Total quantity cannot be less than available quantity'}
            updates.append("total_quantity = %s")
            params.append(total_quantity)
        if available_quantity is not None:
            if available_quantity < 0:
                return {'success': False, 'message': 'Available quantity cannot be negative'}
            updates.append("available_quantity = %s")
            params.append(available_quantity)
        if location:
            updates.append("location = %s")
            params.append(location)
        if description:
            updates.append("description = %s")
            params.append(description)

        if not updates:
            return {'success': False, 'message': 'No updates provided'}

        params.append(book_id)
        query = f"UPDATE book SET {', '.join(updates)}, updated_at = NOW() WHERE book_id = %s"

        try:
            db.execute_query(query, tuple(params))
            return {'success': True, 'message': 'Book updated successfully'}
        except Exception as e:
            return {'success': False, 'message': f'Failed to update book: {str(e)}'}

    @staticmethod
    def delete_book(book_id):
        """Delete a book from the library"""
        # Check if book exists
        book = BookService.get_book_by_id(book_id)
        if not book:
            return {'success': False, 'message': 'Book not found'}

        # Check if book has pending or active borrow records
        check_query = """
            SELECT COUNT(*) as count FROM borrow_record 
            WHERE book_id = %s AND status IN ('pending', 'approved')
        """
        result = db.fetch_one(check_query, (book_id,))
        if result and result['count'] > 0:
            return {'success': False, 'message': 'Cannot delete book with active borrow records'}

        query = "DELETE FROM book WHERE book_id = %s"
        try:
            db.execute_query(query, (book_id,))
            return {'success': True, 'message': 'Book deleted successfully'}
        except Exception as e:
            return {'success': False, 'message': f'Failed to delete book: {str(e)}'}

    @staticmethod
    def get_book_by_id(book_id):
        """Get book by ID"""
        query = "SELECT * FROM book WHERE book_id = %s"
        result = db.fetch_one(query, (book_id,))
        return Book.from_dict(result)

    @staticmethod
    def get_book_by_isbn(isbn):
        """Get book by ISBN"""
        query = "SELECT * FROM book WHERE isbn = %s"
        result = db.fetch_one(query, (isbn,))
        return Book.from_dict(result)

    @staticmethod
    def get_all_books(sort_by='title', order='ASC', page=1, per_page=20):
        """Get all books with pagination and sorting"""
        valid_sort_fields = ['title', 'author', 'category', 'publication_year', 'available_quantity']
        if sort_by not in valid_sort_fields:
            sort_by = 'title'

        order = 'ASC' if order.upper() == 'ASC' else 'DESC'
        offset = (page - 1) * per_page

        query = f"""
            SELECT * FROM book 
            ORDER BY {sort_by} {order}
            LIMIT %s OFFSET %s
        """
        results = db.fetch_all(query, (per_page, offset))
        books = [Book.from_dict(row) for row in results]

        # Get total count
        count_query = "SELECT COUNT(*) as total FROM book"
        count_result = db.fetch_one(count_query)
        total = count_result['total'] if count_result else 0

        return {
            'books': books,
            'total': total,
            'page': page,
            'per_page': per_page,
            'total_pages': (total + per_page - 1) // per_page
        }

    @staticmethod
    def get_available_books():
        """Get all available books"""
        query = "SELECT * FROM book WHERE available_quantity > 0 ORDER BY title"
        results = db.fetch_all(query)
        return [Book.from_dict(row) for row in results]

    @staticmethod
    def get_books_by_category(category):
        """Get books by category"""
        query = "SELECT * FROM book WHERE category = %s ORDER BY title"
        results = db.fetch_all(query, (category,))
        return [Book.from_dict(row) for row in results]

    @staticmethod
    def get_all_categories():
        """Get list of all book categories"""
        query = "SELECT DISTINCT category FROM book ORDER BY category"
        results = db.fetch_all(query)
        return [row['category'] for row in results]

    @staticmethod
    def update_book_quantity(book_id, change):
        """Update available quantity of a book"""
        book = BookService.get_book_by_id(book_id)
        if not book:
            return {'success': False, 'message': 'Book not found'}

        new_quantity = book.available_quantity + change

        if new_quantity < 0:
            return {'success': False, 'message': 'Insufficient available quantity'}

        if new_quantity > book.total_quantity:
            return {'success': False, 'message': 'Available quantity cannot exceed total quantity'}

        query = "UPDATE book SET available_quantity = %s, updated_at = NOW() WHERE book_id = %s"
        try:
            db.execute_query(query, (new_quantity, book_id))
            return {'success': True, 'message': 'Book quantity updated'}
        except Exception as e:
            return {'success': False, 'message': f'Failed to update quantity: {str(e)}'}