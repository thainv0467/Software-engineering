from datetime import datetime, timedelta
from backend.database import db
from backend.models.borrow_record import BorrowRecord
from backend.services.book_service import BookService


class BorrowService:
    @staticmethod
    def create_borrow_request(reader_id, book_id):
        """Create a new borrow request"""
        # Check if book exists and is available
        book = BookService.get_book_by_id(book_id)
        if not book:
            return {'success': False, 'message': 'Book not found'}

        if not book.is_available():
            return {'success': False, 'message': 'Book is not available for borrowing'}

        # Check if reader has pending request for this book
        check_query = """
            SELECT * FROM borrow_record 
            WHERE reader_id = %s AND book_id = %s AND status = 'pending'
        """
        existing = db.fetch_one(check_query, (reader_id, book_id))
        if existing:
            return {'success': False, 'message': 'You already have a pending request for this book'}

        # Check if reader currently has this book borrowed
        check_borrowed = """
            SELECT * FROM borrow_record 
            WHERE reader_id = %s AND book_id = %s AND status = 'approved'
        """
        currently_borrowed = db.fetch_one(check_borrowed, (reader_id, book_id))
        if currently_borrowed:
            return {'success': False, 'message': 'You have already borrowed this book'}

        # Create borrow request
        due_date = datetime.now() + timedelta(days=14)  # 14 days borrowing period
        query = """
            INSERT INTO borrow_record (reader_id, book_id, due_date, status)
            VALUES (%s, %s, %s, 'pending')
        """

        try:
            record_id = db.execute_query(query, (reader_id, book_id, due_date))
            return {
                'success': True,
                'message': 'Borrow request created successfully',
                'record_id': record_id
            }
        except Exception as e:
            return {'success': False, 'message': f'Failed to create request: {str(e)}'}

    @staticmethod
    def approve_borrow_request(record_id, librarian_id):
        """Approve a borrow request"""
        # Get the borrow record
        record = BorrowService.get_borrow_record_by_id(record_id)
        if not record:
            return {'success': False, 'message': 'Borrow record not found'}

        if record.status != 'pending':
            return {'success': False, 'message': 'Only pending requests can be approved'}

        # Check book availability
        book = BookService.get_book_by_id(record.book_id)
        if not book or not book.is_available():
            return {'success': False, 'message': 'Book is no longer available'}

        # Update record status and decrease book quantity
        update_query = """
            UPDATE borrow_record 
            SET status = 'approved', librarian_id = %s, borrow_date = NOW(), updated_at = NOW()
            WHERE record_id = %s
        """

        try:
            db.execute_query(update_query, (librarian_id, record_id))

            # Decrease available quantity
            quantity_result = BookService.update_book_quantity(record.book_id, -1)
            if not quantity_result['success']:
                # Rollback if quantity update fails
                rollback_query = "UPDATE borrow_record SET status = 'pending' WHERE record_id = %s"
                db.execute_query(rollback_query, (record_id,))
                return quantity_result

            return {'success': True, 'message': 'Borrow request approved successfully'}
        except Exception as e:
            return {'success': False, 'message': f'Failed to approve request: {str(e)}'}

    @staticmethod
    def reject_borrow_request(record_id, librarian_id):
        """Reject a borrow request"""
        record = BorrowService.get_borrow_record_by_id(record_id)
        if not record:
            return {'success': False, 'message': 'Borrow record not found'}

        if record.status != 'pending':
            return {'success': False, 'message': 'Only pending requests can be rejected'}

        query = """
            UPDATE borrow_record 
            SET status = 'rejected', librarian_id = %s, updated_at = NOW()
            WHERE record_id = %s
        """

        try:
            db.execute_query(query, (librarian_id, record_id))
            return {'success': True, 'message': 'Borrow request rejected'}
        except Exception as e:
            return {'success': False, 'message': f'Failed to reject request: {str(e)}'}

    @staticmethod
    def return_book(record_id):
        """Process book return"""
        record = BorrowService.get_borrow_record_by_id(record_id)
        if not record:
            return {'success': False, 'message': 'Borrow record not found'}

        if record.status != 'approved':
            return {'success': False, 'message': 'Only approved borrows can be returned'}

        if record.return_date:
            return {'success': False, 'message': 'Book has already been returned'}

        # Update return date and status
        query = """
            UPDATE borrow_record 
            SET return_date = NOW(), status = 'returned', updated_at = NOW()
            WHERE record_id = %s
        """

        try:
            db.execute_query(query, (record_id,))

            # Increase available quantity
            quantity_result = BookService.update_book_quantity(record.book_id, 1)
            if not quantity_result['success']:
                # Rollback if quantity update fails
                rollback_query = """
                    UPDATE borrow_record 
                    SET return_date = NULL, status = 'approved' 
                    WHERE record_id = %s
                """
                db.execute_query(rollback_query, (record_id,))
                return quantity_result

            return {'success': True, 'message': 'Book returned successfully'}
        except Exception as e:
            return {'success': False, 'message': f'Failed to process return: {str(e)}'}

    @staticmethod
    def get_borrow_record_by_id(record_id):
        """Get borrow record by ID"""
        query = "SELECT * FROM borrow_record WHERE record_id = %s"
        result = db.fetch_one(query, (record_id,))
        return BorrowRecord.from_dict(result)

    @staticmethod
    def get_reader_borrow_records(reader_id, status=None):
        """Get all borrow records for a reader"""
        if status:
            query = "SELECT * FROM borrow_record WHERE reader_id = %s AND status = %s ORDER BY created_at DESC"
            results = db.fetch_all(query, (reader_id, status))
        else:
            query = "SELECT * FROM borrow_record WHERE reader_id = %s ORDER BY created_at DESC"
            results = db.fetch_all(query, (reader_id,))

        return [BorrowRecord.from_dict(row) for row in results]

    @staticmethod
    def get_reader_borrowed_books(reader_id):
        """Get currently borrowed books for a reader"""
        query = """
            SELECT br.*, b.title, b.author 
            FROM borrow_record br
            JOIN book b ON br.book_id = b.book_id
            WHERE br.reader_id = %s AND br.status = 'approved'
            ORDER BY br.borrow_date DESC
        """
        results = db.fetch_all(query, (reader_id,))
        return results

    @staticmethod
    def get_pending_requests():
        """Get all pending borrow requests"""
        query = """
            SELECT br.*, u.full_name as reader_name, b.title as book_title
            FROM borrow_record br
            JOIN user u ON br.reader_id = u.user_id
            JOIN book b ON br.book_id = b.book_id
            WHERE br.status = 'pending'
            ORDER BY br.created_at ASC
        """
        results = db.fetch_all(query)
        return results

    @staticmethod
    def get_all_borrow_records(status=None):
        """Get all borrow records"""
        if status:
            query = """
                SELECT br.*, u.full_name as reader_name, b.title as book_title
                FROM borrow_record br
                JOIN user u ON br.reader_id = u.user_id
                JOIN book b ON br.book_id = b.book_id
                WHERE br.status = %s
                ORDER BY br.created_at DESC
            """
            results = db.fetch_all(query, (status,))
        else:
            query = """
                SELECT br.*, u.full_name as reader_name, b.title as book_title
                FROM borrow_record br
                JOIN user u ON br.reader_id = u.user_id
                JOIN book b ON br.book_id = b.book_id
                ORDER BY br.created_at DESC
            """
            results = db.fetch_all(query)

        return results

    @staticmethod
    def get_overdue_books():
        """Get all overdue books"""
        query = """
            SELECT br.*, u.full_name as reader_name, u.email, b.title as book_title
            FROM borrow_record br
            JOIN user u ON br.reader_id = u.user_id
            JOIN book b ON br.book_id = b.book_id
            WHERE br.status = 'approved' AND br.due_date < NOW()
            ORDER BY br.due_date ASC
        """
        results = db.fetch_all(query)
        return results