"""
Configuration file for Library Management System
Compatible with Python 3.13+
"""

import os
from typing import Final

# Database Configuration
DB_CONFIG: Final[dict] = {
    'host': os.getenv('DB_HOST', 'localhost'),
    'database': os.getenv('DB_NAME', 'library_db'),
    'user': os.getenv('DB_USER', 'root'),
    'password': os.getenv('DB_PASSWORD', '123456'),
}

# Application Configuration
APP_CONFIG: Final[dict] = {
    'debug': os.getenv('DEBUG', 'True').lower() == 'true',
    'version': '1.0.0',
    'borrow_period_days': 14,  # Default borrow period
    'max_books_per_user': 5,   # Maximum books a user can borrow
}

# Security Configuration
SECURITY_CONFIG: Final[dict] = {
    'password_min_length': 8,
    'hash_algorithm': 'sha256',
}

# Pagination Configuration
PAGINATION_CONFIG: Final[dict] = {
    'default_page_size': 20,
    'max_page_size': 100,
}