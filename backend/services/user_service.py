import hashlib
import re
from backend.database import db
from backend.models.user import User, Reader, Librarian


class UserService:
    @staticmethod
    def hash_password(password):
        """Hash password using SHA256"""
        return hashlib.sha256(password.encode()).hexdigest()

    @staticmethod
    def validate_email(email):
        """Validate email format"""
        pattern = r'^[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}$'
        return re.match(pattern, email) is not None

    @staticmethod
    def validate_phone(phone):
        """Validate phone number (10 digits)"""
        return len(phone) == 10 and phone.isdigit()

    @staticmethod
    def register_user(full_name, email, phone_number, password, role='reader'):
        """Register a new user"""
        # Validate input
        if not all([full_name, email, phone_number, password]):
            return {'success': False, 'message': 'All fields are required'}

        if not UserService.validate_email(email):
            return {'success': False, 'message': 'Invalid email format'}

        if not UserService.validate_phone(phone_number):
            return {'success': False, 'message': 'Phone number must be 10 digits'}

        # Check if email already exists
        existing_user = UserService.get_user_by_email(email)
        if existing_user:
            return {'success': False, 'message': 'Email already registered'}

        # Hash password
        password_hash = UserService.hash_password(password)

        # Insert user into database
        query = """
            INSERT INTO user (full_name, email, phone_number, password_hash, role)
            VALUES (%s, %s, %s, %s, %s)
        """
        try:
            user_id = db.execute_query(query, (full_name, email, phone_number, password_hash, role))
            return {
                'success': True,
                'message': 'Registration successful',
                'user_id': user_id
            }
        except Exception as e:
            return {'success': False, 'message': f'Registration failed: {str(e)}'}

    @staticmethod
    def login(email, password):
        """Authenticate user login"""
        if not email or not password:
            return {'success': False, 'message': 'Email and password are required'}

        # Get user by email
        user = UserService.get_user_by_email(email)
        if not user:
            return {'success': False, 'message': 'Invalid email or password'}

        # Verify password
        password_hash = UserService.hash_password(password)
        if user.password_hash != password_hash:
            return {'success': False, 'message': 'Invalid email or password'}

        # Return user data without password
        user_data = user.to_dict()
        return {
            'success': True,
            'message': 'Login successful',
            'user': user_data
        }

    @staticmethod
    def get_user_by_id(user_id):
        """Get user by ID"""
        query = "SELECT * FROM user WHERE user_id = %s"
        result = db.fetch_one(query, (user_id,))
        return User.from_dict(result)

    @staticmethod
    def get_user_by_email(email):
        """Get user by email"""
        query = "SELECT * FROM user WHERE email = %s"
        result = db.fetch_one(query, (email,))
        return User.from_dict(result)

    @staticmethod
    def update_user_info(user_id, full_name=None, phone_number=None):
        """Update user information"""
        updates = []
        params = []

        if full_name:
            updates.append("full_name = %s")
            params.append(full_name)

        if phone_number:
            if not UserService.validate_phone(phone_number):
                return {'success': False, 'message': 'Invalid phone number'}
            updates.append("phone_number = %s")
            params.append(phone_number)

        if not updates:
            return {'success': False, 'message': 'No updates provided'}

        params.append(user_id)
        query = f"UPDATE user SET {', '.join(updates)}, updated_at = NOW() WHERE user_id = %s"

        try:
            db.execute_query(query, tuple(params))
            return {'success': True, 'message': 'User information updated successfully'}
        except Exception as e:
            return {'success': False, 'message': f'Update failed: {str(e)}'}

    @staticmethod
    def change_password(user_id, old_password, new_password):
        """Change user password"""
        user = UserService.get_user_by_id(user_id)
        if not user:
            return {'success': False, 'message': 'User not found'}

        # Verify old password
        old_password_hash = UserService.hash_password(old_password)
        if user.password_hash != old_password_hash:
            return {'success': False, 'message': 'Incorrect old password'}

        # Update password
        new_password_hash = UserService.hash_password(new_password)
        query = "UPDATE user SET password_hash = %s, updated_at = NOW() WHERE user_id = %s"

        try:
            db.execute_query(query, (new_password_hash, user_id))
            return {'success': True, 'message': 'Password changed successfully'}
        except Exception as e:
            return {'success': False, 'message': f'Password change failed: {str(e)}'}

    @staticmethod
    def get_all_readers():
        """Get all readers"""
        query = "SELECT * FROM user WHERE role = 'reader'"
        results = db.fetch_all(query)
        return [User.from_dict(row) for row in results]

    @staticmethod
    def get_all_librarians():
        """Get all librarians"""
        query = "SELECT * FROM user WHERE role = 'librarian'"
        results = db.fetch_all(query)
        return [User.from_dict(row) for row in results]