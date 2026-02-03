import mysql.connector
from mysql.connector import Error
from contextlib import contextmanager
from typing import Any, Optional


class Database:
    def __init__(self, host: str = 'localhost', database: str = 'library_db',
                 user: str = 'root', password: str = ''):
        self.host = host
        self.database = database
        self.user = user
        self.password = password
        self.connection: Optional[mysql.connector.MySQLConnection] = None

    def connect(self):
        """Establish database connection"""
        try:
            self.connection = mysql.connector.connect(
                host=self.host,
                database=self.database,
                user=self.user,
                password=self.password
            )
            if self.connection.is_connected():
                print("Successfully connected to MySQL database")
                return self.connection
        except Error as e:
            print(f"Error connecting to MySQL: {e}")
            return None

    def disconnect(self):
        """Close database connection"""
        if self.connection and self.connection.is_connected():
            self.connection.close()
            print("MySQL connection closed")

    @contextmanager
    def get_cursor(self):
        """Context manager for cursor"""
        cursor = self.connection.cursor(dictionary=True)
        try:
            yield cursor
            self.connection.commit()
        except Error as e:
            self.connection.rollback()
            print(f"Database error: {e}")
            raise
        finally:
            cursor.close()

    def execute_query(self, query: str, params: Optional[tuple] = None) -> Any:
        """Execute a query that modifies data"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute(query, params or ())
                return cursor.lastrowid
        except Error as e:
            print(f"Error executing query: {e}")
            raise

    def fetch_one(self, query: str, params: Optional[tuple] = None) -> Optional[dict]:
        """Fetch single record"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute(query, params or ())
                return cursor.fetchone()
        except Error as e:
            print(f"Error fetching data: {e}")
            return None

    def fetch_all(self, query: str, params: Optional[tuple] = None) -> list[dict]:
        """Fetch all records"""
        try:
            with self.get_cursor() as cursor:
                cursor.execute(query, params or ())
                # Lấy tên các cột để tạo dictionary
                columns = [col[0] for col in cursor.description]
                return [dict(zip(columns, row)) for row in cursor.fetchall()]
        except Error as e:
            print(f"Error fetching data: {e}")
            return []


# Global database instance
from backend.config import DB_CONFIG

db = Database(**DB_CONFIG)