from datetime import datetime


class User:
    def __init__(self, user_id=None, full_name=None, email=None, phone_number=None,
                 password_hash=None, role='reader', created_at=None, updated_at=None):
        self.user_id = user_id
        self.full_name = full_name
        self.email = email
        self.phone_number = phone_number
        self.password_hash = password_hash
        self.role = role
        self.created_at = created_at or datetime.now()
        self.updated_at = updated_at or datetime.now()

    def to_dict(self):
        """Convert User object to dictionary"""
        return {
            'user_id': self.user_id,
            'full_name': self.full_name,
            'email': self.email,
            'phone_number': self.phone_number,
            'role': self.role,
            'created_at': self.created_at.isoformat() if isinstance(self.created_at, datetime) else self.created_at,
            'updated_at': self.updated_at.isoformat() if isinstance(self.updated_at, datetime) else self.updated_at
        }

    @staticmethod
    def from_dict(data):
        """Create User object from dictionary"""
        if not data:
            return None
        return User(
            user_id=data.get('user_id'),
            full_name=data.get('full_name'),
            email=data.get('email'),
            phone_number=data.get('phone_number'),
            password_hash=data.get('password_hash'),
            role=data.get('role', 'reader'),
            created_at=data.get('created_at'),
            updated_at=data.get('updated_at')
        )

    def __repr__(self):
        return f"User(id={self.user_id}, name={self.full_name}, role={self.role})"


class Reader(User):
    """Reader class inherits from User"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.role = 'reader'

    def browse_books(self):
        """Browse books - to be implemented in service layer"""
        pass

    def search_books(self, keyword):
        """Search books - to be implemented in service layer"""
        pass

    def borrow_book(self, book_id):
        """Borrow book - to be implemented in service layer"""
        pass


class Librarian(User):
    """Librarian class inherits from User"""

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        self.role = 'librarian'

    def approve_borrow(self, record_id):
        """Approve borrow request - to be implemented in service layer"""
        pass

    def manage_book(self, action, book_data):
        """Manage books - to be implemented in service layer"""
        pass