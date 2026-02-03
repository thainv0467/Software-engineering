# Library Management System - Test Results Report

## ISSUES FOUND

### 1. REGISTER ACCOUNT - Issue with Empty Email Test
**Problem**: Test case "Empty email" failed because the username "testemail" was already used in a previous test.
**Expected**: Should allow registration with empty email
**Actual**: Failed with "Username already exists"
**Fix**: Use unique username for each test case

### 2. BORROW BOOK - Issue with Invalid User ID Validation
**Problem**: System allows borrowing with invalid user ID (99999)
**Expected**: Should reject borrow requests for non-existent users
**Actual**: System accepts the request and creates a database record
**Location**: `request_borrow()` function in `db/database.py`
**Fix**: Add user existence validation

### 3. APPROVE BORROW - Critical Error
**Problem**: System crashes when trying to approve a borrow request
**Error**: `TypeError: 'NoneType' object is not subscriptable` at line 186 in database.py
**Cause**: The query `SELECT book_id FROM borrow_records WHERE id = ? AND status = 'pending'` returns None, but code tries to access `bid = r[0]`
**Fix**: Add proper null checking

### 4. DATABASE SCHEMA - Missing Fields
**Problem**: The specifications mention several fields that are missing from the database:
- `full_name` in users table (required for registration)
- `category` in books table (required for search)
- `available_quantity` vs `quantity` inconsistency
- `librarian_id` in borrow_records (required for approval tracking)

## COMPLIANCE ANALYSIS

### ✅ WORKING FEATURES:
1. **Login** - Password hashing, role determination work correctly
2. **Search Books** - Basic search by title/author works
3. **Register Account** - Basic registration works (except email validation edge case)

### ❌ BROKEN FEATURES:
1. **Borrow Book** - Missing user validation
2. **Approve/Reject Borrow** - Critical crash bug
3. **Return Book** - Not tested due to approval failure
4. **Manage Book** - Not tested due to cascading failures

## SPECIFICATION DEVIATIONS

### 1. Input Field Mismatches:
- **Spec**: `full_name, email, password` for registration
- **Code**: `username, password, email` (missing full_name, using username instead)

### 2. Search Functionality:
- **Spec**: Search by `title / author / category`
- **Code**: Search by `title / author / isbn` (category field doesn't exist)

### 3. Book Management:
- **Spec**: `title, author, category, quantity, description`
- **Code**: `title, author, isbn, quantity` (missing category, description; has isbn instead)

### 4. Borrow Process:
- **Spec**: Should check `available_quantity > 0`
- **Code**: Checks `quantity` but doesn't validate user existence

## RECOMMENDED FIXES

### Priority 1 (Critical):
1. Fix the approve_borrow() crash by adding null checks
2. Add user validation in request_borrow()
3. Fix test case username conflicts

### Priority 2 (Major):
1. Add missing database fields (full_name, category, description, librarian_id)
2. Update registration to use full_name instead of username
3. Update search to include category field

### Priority 3 (Minor):
1. Add input validation for all edge cases
2. Implement proper error messages
3. Add librarian role checking in approve/reject functions

## CONCLUSION

The system has **significant compliance issues** with the specifications. While basic functionality works, there are critical bugs that prevent the core borrowing workflow from functioning properly. The database schema needs to be updated to match the specification requirements.

**Overall Compliance: ~40%** - Major architectural changes needed.
