-- Create database
CREATE DATABASE IF NOT EXISTS library_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
USE library_db;

-- Table 1: USER
CREATE TABLE IF NOT EXISTS user (
    user_id CHAR(11) PRIMARY KEY AUTO_INCREMENT,
    full_name VARCHAR(100) NOT NULL,
    email VARCHAR(100) NOT NULL UNIQUE,
    phone_number CHAR(10) NOT NULL,
    password_hash VARCHAR(200) NOT NULL,
    role ENUM('reader', 'librarian') NOT NULL DEFAULT 'reader',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_email (email),
    INDEX idx_role (role)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Table 2: BOOK
CREATE TABLE IF NOT EXISTS book (
    book_id CHAR(12) PRIMARY KEY AUTO_INCREMENT,
    title VARCHAR(200) NOT NULL,
    author VARCHAR(100) NOT NULL,
    isbn CHAR(20) UNIQUE,
    category VARCHAR(200) NOT NULL,
    publisher VARCHAR(100),
    publication_year INT,
    total_quantity INT NOT NULL DEFAULT 1,
    available_quantity INT NOT NULL DEFAULT 1,
    location VARCHAR(100),
    description TEXT,
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    INDEX idx_title (title),
    INDEX idx_author (author),
    INDEX idx_category (category),
    INDEX idx_isbn (isbn),
    CHECK (total_quantity >= 0),
    CHECK (available_quantity >= 0),
    CHECK (available_quantity <= total_quantity)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Table 3: BORROW_RECORD
CREATE TABLE IF NOT EXISTS borrow_record (
    record_id CHAR(10) PRIMARY KEY AUTO_INCREMENT,
    reader_id CHAR(11) NOT NULL,
    book_id CHAR(12) NOT NULL,
    librarian_id CHAR(11),
    borrow_date DATE,
    due_date DATE NOT NULL,
    return_date DATE,
    status ENUM('pending', 'approved', 'rejected', 'returned') NOT NULL DEFAULT 'pending',
    created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
    updated_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP ON UPDATE CURRENT_TIMESTAMP,
    FOREIGN KEY (reader_id) REFERENCES user(user_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (book_id) REFERENCES book(book_id) ON DELETE RESTRICT ON UPDATE CASCADE,
    FOREIGN KEY (librarian_id) REFERENCES user(user_id) ON DELETE SET NULL ON UPDATE CASCADE,
    INDEX idx_reader (reader_id),
    INDEX idx_book (book_id),
    INDEX idx_status (status),
    INDEX idx_due_date (due_date)
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb4 COLLATE=utf8mb4_unicode_ci;

-- Insert sample data

-- Insert sample users (password is 'password123' hashed with SHA256)
INSERT INTO user (full_name, email, phone_number, password_hash, role) VALUES
('Nguyen Van A', 'reader1@example.com', '0901234567', '123123412125', 'reader'),
('Tran Thi B', 'reader2@example.com', '0902234567', '124513251325', 'reader'),
('Le Van C', 'librarian1@example.com', '0903234567', '1242135', 'librarian'),
('Pham Thi D', 'librarian2@example.com', '0904234567', '12342342134', 'librarian');

-- Insert sample books
INSERT INTO book (title, author, isbn, category, publisher, publication_year, total_quantity, available_quantity, location, description) VALUES
('Clean Code', 'Robert C. Martin', '9780132350884', 'Programming', 'Prentice Hall', 2008, 5, 5, 'A-101', 'A handbook of agile software craftsmanship'),
('The Pragmatic Programmer', 'Andrew Hunt', '9780201616224', 'Programming', 'Addison-Wesley', 1999, 3, 3, 'A-102', 'From journeyman to master'),
('Design Patterns', 'Gang of Four', '9780201633612', 'Software Engineering', 'Addison-Wesley', 1994, 4, 4, 'A-103', 'Elements of reusable object-oriented software'),
('Introduction to Algorithms', 'Thomas H. Cormen', '9780262033848', 'Computer Science', 'MIT Press', 2009, 6, 6, 'B-201', 'Third Edition'),
('Database System Concepts', 'Abraham Silberschatz', '9780073523323', 'Database', 'McGraw-Hill', 2010, 5, 5, 'B-202', 'Sixth Edition'),
('Harry Potter and the Philosopher Stone', 'J.K. Rowling', '9780747532699', 'Fiction', 'Bloomsbury', 1997, 10, 10, 'C-301', 'First book in the Harry Potter series'),
('To Kill a Mockingbird', 'Harper Lee', '9780061120084', 'Fiction', 'Harper Perennial', 1960, 8, 8, 'C-302', 'Classic American literature'),
('1984', 'George Orwell', '9780451524935', 'Fiction', 'Signet Classic', 1949, 7, 7, 'C-303', 'Dystopian social science fiction'),
('The Great Gatsby', 'F. Scott Fitzgerald', '9780743273565', 'Fiction', 'Scribner', 1925, 6, 6, 'C-304', 'American classic'),
('Python Crash Course', 'Eric Matthes', '9781593279288', 'Programming', 'No Starch Press', 2019, 8, 8, 'A-104', 'A hands-on, project-based introduction to programming');

-- Insert sample borrow records
INSERT INTO borrow_record (reader_id, book_id, librarian_id, borrow_date, due_date, status) VALUES
('1', '1', '3', '2026-01-10', '2026-01-24', 'approved'),
('2', '6', '3', '2026-01-15', '2026-01-29', 'approved'),
('1', '4', NULL, NULL, '2026-02-08', 'pending'),
('2', '2', NULL, NULL, '2026-02-08', 'pending');

-- Update available quantities for borrowed books
UPDATE book SET available_quantity = available_quantity - 1 WHERE book_id IN ('1', '6');