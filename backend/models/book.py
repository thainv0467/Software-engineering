from datetime import datetime


class Book:
    def __init__(self, book_id=None, title=None, author=None, isbn=None,
                 category=None, publisher=None, publication_year=None,
                 total_quantity=1, available_quantity=1, location=None,
                 description=None, created_at=None, updated_at=None):
        self.book_id = book_id
        self.title = title
        self.author = author
        self.isbn = isbn
        self.category = category
        self.publisher = publisher
        self.publication_year = publication_year
        self.total_quantity = total_quantity
        self.available_quantity = available_quantity
        self.location = location
        self.description = description
        self.created_at = created_at or datetime.now()
        self.updated_at = updated_at or datetime.now()

    def to_dict(self):
        """Convert Book object to dictionary"""
        return {
            'book_id': self.book_id,
            'title': self.title,
            'author': self.author,
            'isbn': self.isbn,
            'category': self.category,
            'publisher': self.publisher,
            'publication_year': self.publication_year,
            'total_quantity': self.total_quantity,
            'available_quantity': self.available_quantity,
            'location': self.location,
            'description': self.description,
            'created_at': self.created_at.isoformat() if isinstance(self.created_at, datetime) else self.created_at,
            'updated_at': self.updated_at.isoformat() if isinstance(self.updated_at, datetime) else self.updated_at
        }

    @staticmethod
    def from_dict(data):
        """Create Book object from dictionary"""
        if not data:
            return None
        return Book(
            book_id=data.get('book_id'),
            title=data.get('title'),
            author=data.get('author'),
            isbn=data.get('isbn'),
            category=data.get('category'),
            publisher=data.get('publisher'),
            publication_year=data.get('publication_year'),
            total_quantity=data.get('total_quantity', 1),
            available_quantity=data.get('available_quantity', 1),
            location=data.get('location'),
            description=data.get('description'),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at')
        )

    def get_details(self):
        """Get detailed book information"""
        return self.to_dict()

    def update_available_quantity(self, change):
        """Update available quantity"""
        self.available_quantity += change
        if self.available_quantity < 0:
            raise ValueError("Available quantity cannot be negative")
        if self.available_quantity > self.total_quantity:
            raise ValueError("Available quantity cannot exceed total quantity")

    def is_available(self):
        """Check if book is available for borrowing"""
        return self.available_quantity > 0

    def __repr__(self):
        return f"Book(id={self.book_id}, title={self.title}, available={self.available_quantity})"