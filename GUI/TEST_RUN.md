# Cách test chạy GUI (Library Management System)

## 1. Chạy ứng dụng

Mở terminal / PowerShell tại **thư mục gốc project** (`ProgAndTest_Group07`), chạy:

```bash
python run.py
```

Hoặc:

```bash
python -m gui.main
```

(Lưu ý: `run.py` tự khởi tạo DB và thêm sách mẫu; `gui.main` không init DB.)

**Nên dùng `python run.py`** để test đầy đủ.

---

## 2. Các bước test nhanh

### Guest (chưa đăng nhập)
- **Search Book**: Mở cửa sổ tìm sách → Search / Show all → double-click 1 dòng để xem chi tiết.
- **Login**: Mở form đăng nhập (cần có user đã đăng ký).
- **Register**: Đăng ký user mới (username, password, confirm, email).

### Sau khi Login (Reader)
- **Search Book**, **Borrow Book**, **Return Book**, **My Borrowed Books**.
- **Change Password**, **Logout**.

### Librarian
- Đăng nhập bằng user có `role = librarian`. (Mặc định đăng ký là `reader`; cần có sẵn user librarian trong DB hoặc người A cung cấp.)
- **Manage Books**: Add / Edit / View / Delete sách.
- **Approve Borrow Requests**: Duyệt hoặc từ chối yêu cầu mượn.
- **View All Books**: Giống Search, xem tất cả sách.
- **Change Password**, **Logout**.

---

## 3. Tạo user Librarian để test

DB dùng SQLite, file `library.db` ở thư mục gốc. Có thể dùng script hoặc sửa DB:

```python
# Tạo librarian (chạy 1 lần, từ thư mục gốc)
import sys; sys.path.insert(0, ".")
from db.database import _conn, _hash

with _conn() as c:
    c.execute(
        "INSERT OR REPLACE INTO users (id, username, password_hash, email, role) VALUES (1, 'admin', ?, '', 'librarian')",
        (_hash("admin123"),)
    )
```

Hoặc đăng ký bình thường rồi trong DB đổi `role` của user đó thành `librarian`.

---

## 4. Cấu trúc khi chạy

```
ProgAndTest_Group07/
├── run.py          ← entry point để test
├── library.db      ← tạo tự động khi chạy run.py
├── db/
├── backend/
└── gui/
```

---

## 5. Lỗi thường gặp

| Lỗi | Cách xử lý |
|-----|------------|
| `ModuleNotFoundError: No module named 'backend'` | Chạy từ **thư mục gốc** (nơi có `run.py`), không chạy từ `gui/`. |
| `ModuleNotFoundError: No module named 'db'` | Đảm bảo có thư mục `db/` và file `db/database.py`. |
| Cửa sổ không mở / crash | Kiểm tra đã cài Python với tkinter (thường đi kèm Python). |
| Login không được | Đăng ký user mới trước, rồi dùng user đó để login. |

---

## 6. Tạo user Librarian để test

```bash
python create_librarian.py
```

Sau đó đăng nhập: **librarian** / **lib123** để vào Librarian Home.

---

## 7. Chạy bằng pytest (nếu có test)

```bash
pip install pytest
pytest tests/ -v
```

(GUI không bắt buộc pytest; phần trên chỉ để chạy app và test tay.)

---

## 8. Lưu ý

- Chạy terminal **không** “Run as administrator” nếu Cursor báo lỗi sandbox.
- Đảm bảo chạy từ thư mục gốc project (có `run.py`, `gui/`, `db/`, `backend/`).
