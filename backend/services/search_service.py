from backend.database import db
from backend.models.book import Book


class SearchService:
    @staticmethod
    def search_books(keyword, category=None, sort_by='title', order='ASC', page=1, per_page=20):
        """
        Search books by keyword in title, author, or ISBN
        Optional filter by category
        """
        valid_sort_fields = ['title', 'author', 'category', 'publication_year', 'available_quantity']
        if sort_by not in valid_sort_fields:
            sort_by = 'title'

        order = 'ASC' if order.upper() == 'ASC' else 'DESC'
        offset = (page - 1) * per_page

        # Build search query
        conditions = []
        params = []

        if keyword:
            keyword_pattern = f"%{keyword}%"
            conditions.append("(title LIKE %s OR author LIKE %s OR isbn LIKE %s)")
            params.extend([keyword_pattern, keyword_pattern, keyword_pattern])

        if category:
            conditions.append("category = %s")
            params.append(category)

        where_clause = " AND ".join(conditions) if conditions else "1=1"

        # Search query
        query = f"""
            SELECT * FROM book 
            WHERE {where_clause}
            ORDER BY {sort_by} {order}
            LIMIT %s OFFSET %s
        """
        params.extend([per_page, offset])

        results = db.fetch_all(query, tuple(params))
        books = [Book.from_dict(row) for row in results]

        # Get total count
        count_query = f"SELECT COUNT(*) as total FROM book WHERE {where_clause}"
        count_params = params[:-2]  # Remove LIMIT and OFFSET params
        count_result = db.fetch_one(count_query, tuple(count_params))
        total = count_result['total'] if count_result else 0

        return {
            'books': books,
            'total': total,
            'page': page,
            'per_page': per_page,
            'total_pages': (total + per_page - 1) // per_page,
            'keyword': keyword,
            'category': category
        }

    @staticmethod
    def search_by_title(title, exact_match=False):
        """Search books by title"""
        if exact_match:
            query = "SELECT * FROM book WHERE title = %s"
            results = db.fetch_all(query, (title,))
        else:
            query = "SELECT * FROM book WHERE title LIKE %s"
            results = db.fetch_all(query, (f"%{title}%",))

        return [Book.from_dict(row) for row in results]

    @staticmethod
    def search_by_author(author):
        """Search books by author"""
        query = "SELECT * FROM book WHERE author LIKE %s ORDER BY title"
        results = db.fetch_all(query, (f"%{author}%",))
        return [Book.from_dict(row) for row in results]

    @staticmethod
    def search_by_isbn(isbn):
        """Search book by ISBN (exact match)"""
        query = "SELECT * FROM book WHERE isbn = %s"
        result = db.fetch_one(query, (isbn,))
        return Book.from_dict(result)

    @staticmethod
    def browse_books_by_category(category, page=1, per_page=20):
        """Browse books by category with pagination"""
        offset = (page - 1) * per_page

        query = """
            SELECT * FROM book 
            WHERE category = %s
            ORDER BY title
            LIMIT %s OFFSET %s
        """
        results = db.fetch_all(query, (category, per_page, offset))
        books = [Book.from_dict(row) for row in results]

        # Get total count
        count_query = "SELECT COUNT(*) as total FROM book WHERE category = %s"
        count_result = db.fetch_one(count_query, (category,))
        total = count_result['total'] if count_result else 0

        return {
            'books': books,
            'total': total,
            'page': page,
            'per_page': per_page,
            'total_pages': (total + per_page - 1) // per_page,
            'category': category
        }

    @staticmethod
    def get_book_details(book_id):
        """Get detailed information of a book"""
        query = "SELECT * FROM book WHERE book_id = %s"
        result = db.fetch_one(query, (book_id,))
        book = Book.from_dict(result)

        if not book:
            return None

        # Get borrowing statistics
        stats_query = """
            SELECT 
                COUNT(*) as total_borrows,
                SUM(CASE WHEN status = 'approved' THEN 1 ELSE 0 END) as currently_borrowed,
                SUM(CASE WHEN status = 'pending' THEN 1 ELSE 0 END) as pending_requests
            FROM borrow_record
            WHERE book_id = %s
        """
        stats = db.fetch_one(stats_query, (book_id,))

        book_dict = book.to_dict()
        if stats:
            book_dict['statistics'] = {
                'total_borrows': stats['total_borrows'],
                'currently_borrowed': stats['currently_borrowed'],
                'pending_requests': stats['pending_requests']
            }

        return book_dict

    @staticmethod
    def advanced_search(title=None, author=None, category=None,
                        publication_year=None, available_only=False,
                        sort_by='title', order='ASC', page=1, per_page=20):
        """
        Advanced search with multiple filters
        """
        valid_sort_fields = ['title', 'author', 'category', 'publication_year', 'available_quantity']
        if sort_by not in valid_sort_fields:
            sort_by = 'title'

        order = 'ASC' if order.upper() == 'ASC' else 'DESC'
        offset = (page - 1) * per_page

        conditions = []
        params = []

        if title:
            conditions.append("title LIKE %s")
            params.append(f"%{title}%")

        if author:
            conditions.append("author LIKE %s")
            params.append(f"%{author}%")

        if category:
            conditions.append("category = %s")
            params.append(category)

        if publication_year:
            conditions.append("publication_year = %s")
            params.append(publication_year)

        if available_only:
            conditions.append("available_quantity > 0")

        where_clause = " AND ".join(conditions) if conditions else "1=1"

        query = f"""
            SELECT * FROM book 
            WHERE {where_clause}
            ORDER BY {sort_by} {order}
            LIMIT %s OFFSET %s
        """
        params.extend([per_page, offset])

        results = db.fetch_all(query, tuple(params))
        books = [Book.from_dict(row) for row in results]

        # Get total count
        count_query = f"SELECT COUNT(*) as total FROM book WHERE {where_clause}"
        count_params = params[:-2]
        count_result = db.fetch_one(count_query, tuple(count_params))
        total = count_result['total'] if count_result else 0

        return {
            'books': books,
            'total': total,
            'page': page,
            'per_page': per_page,
            'total_pages': (total + per_page - 1) // per_page,
            'filters': {
                'title': title,
                'author': author,
                'category': category,
                'publication_year': publication_year,
                'available_only': available_only
            }
        }