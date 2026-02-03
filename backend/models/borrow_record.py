
from datetime import datetime, timedelta

class BorrowRecord:
    def __init__(self, record_id=None, reader_id=None, book_id=None,
                 librarian_id=None, borrow_date=None, due_date=None,
                 return_date=None, status='pending', created_at=None, updated_at=None):
        self.record_id = record_id
        self.reader_id = reader_id
        self.book_id = book_id
        self.librarian_id = librarian_id
        self.borrow_date = borrow_date
        self.due_date = due_date or (datetime.now() + timedelta(days=14))  # Default 14 days
        self.return_date = return_date
        self.status = status  # pending, approved, rejected, returned
        self.created_at = created_at or datetime.now()
        self.updated_at = updated_at or datetime.now()

    def to_dict(self):
        """Convert BorrowRecord object to dictionary"""
        return {
            'record_id': self.record_id,
            'reader_id': self.reader_id,
            'book_id': self.book_id,
            'librarian_id': self.librarian_id,
            'borrow_date': self.borrow_date.isoformat() if isinstance(self.borrow_date, datetime) else self.borrow_date,
            'due_date': self.due_date.isoformat() if isinstance(self.due_date, datetime) else self.due_date,
            'return_date': self.return_date.isoformat() if isinstance(self.return_date,
                                                                      datetime) else self.return_date if self.return_date else None,
            'status': self.status,
            'created_at': self.created_at.isoformat() if isinstance(self.created_at, datetime) else self.created_at,
            'updated_at': self.updated_at.isoformat() if isinstance(self.updated_at, datetime) else self.updated_at
        }

    @staticmethod
    def from_dict(data):
        """Create BorrowRecord object from dictionary"""
        if not data:
            return None
        return BorrowRecord(
            record_id=data.get('record_id'),
            reader_id=data.get('reader_id'),
            book_id=data.get('book_id'),
            librarian_id=data.get('librarian_id'),
            borrow_date=data.get('borrow_date'),
            due_date=data.get('due_date'),
            return_date=data.get('return_date'),
            status=data.get('status', 'pending'),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at')
        )

    def approve(self, librarian_id):
        """Approve borrow request"""
        if self.status != 'pending':
            raise ValueError("Only pending requests can be approved")
        self.status = 'approved'
        self.librarian_id = librarian_id
        self.borrow_date = datetime.now()
        self.updated_at = datetime.now()

    def reject(self, librarian_id):
        """Reject borrow request"""
        if self.status != 'pending':
            raise ValueError("Only pending requests can be rejected")
        self.status = 'rejected'
        self.librarian_id = librarian_id
        self.updated_at = datetime.now()

    def mark_returned(self):
        """Mark book as returned"""
        if self.status != 'approved':
            raise ValueError("Only approved borrows can be returned")
        self.status = 'returned'
        self.return_date = datetime.now()
        self.updated_at = datetime.now()

    def is_overdue(self):
        """Check if book is overdue"""
        if self.status == 'approved' and not self.return_date:
            return datetime.now() > self.due_date
        return False

    def __repr__(self):
        return f"BorrowRecord(id={self.record_id}, reader={self.reader_id}, book={self.book_id}, status={self.status})"