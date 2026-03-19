# Hướng Dẫn Cài Đặt và Chạy Project

Hệ thống Hỗ trợ Dạy học Tin học (Flipped Classroom) - Một ứng dụng nộp bài và quản lý lớp học dành cho Giáo viên, Học sinh và Admin.

## 1. Yêu cầu hệ thống (Prerequisites)
- **Python**: Phiên bản 3.9 trở lên (Khuyến nghị 3.10+).
- **Trình duyệt**: Chrome, Firefox hoặc Edge mới nhất.

## 2. Các thư viện cần thiết (Libraries)
Dự án được xây dựng trên Flask và sử dụng các thư viện sau:
- `Flask`: Framework chính cho backend.
- `Flask-SQLAlchemy`: Quản lý cơ sở dữ liệu (SQLite).
- `Werkzeug`: Xử lý bảo mật file upload và mật khẩu.

## 3. Các bước cài đặt

### Bước 1: Tải mã nguồn
Đảm bảo bạn đã giải nén toàn bộ thư mục `HethongTinhoc` vào máy tính mới.

### Bước 2: Tạo môi trường ảo (Khuyến nghị)
Mở terminal (CMD hoặc PowerShell) tại thư mục chứa dự án và chạy:
```bash
python -m venv venv
```
Kích hoạt môi trường ảo:
- **Windows**: `venv\Scripts\activate`
- **macOS/Linux**: `source venv/bin/activate`

### Bước 3: Cài đặt thư viện
Chạy lệnh sau để cài đặt tất cả các dependencies từ file `requirements.txt`:
```bash
pip install -r requirements.txt
```

## 4. Cách chạy ứng dụng

1.  Đảm bảo bạn đang ở trong thư mục `HethongTinhoc`.
2.  Chạy lệnh khởi động server:
    ```bash
    python app.py
    ```
3.  Mở trình duyệt và truy cập địa chỉ: [http://127.0.0.1:5000](http://127.0.0.1:5000)

## 5. Tài khoản dùng thử (Default Accounts)
Sau khi chạy ứng dụng lần đầu, hệ thống sẽ tự động khởi tạo dữ liệu mẫu (Seeding):
- **Admin**: `admin` / `123456`
- **Giáo viên**: `teacher1` / `123456`
- **Học sinh**: `student1` / `123456`

## 6. Cấu trúc thư mục quan trọng
- `static/uploads/`: Nơi lưu trữ các file bài giảng và bài nộp của học sinh (Hệ thống sẽ tự tạo nếu chưa có).
- `app.db`: File cơ sở dữ liệu SQLite chứa toàn bộ thông tin hệ thống.

---
**Lưu ý**: Nếu bạn gặp lỗi về quyền ghi file, hãy đảm bảo thư mục dự án không ở chế độ "Read-only".
