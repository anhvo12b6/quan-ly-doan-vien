# Hệ thống Quản lý Đoàn viên - Đại học Quang Trung

Hệ thống quản lý đoàn viên được xây dựng bằng Flask Python.

## Cài đặt

### 1. Tạo virtual environment

```bash
python -m venv venv
venv\Scripts\activate
```

### 2. Cài đặt dependencies

```bash
pip install -r requirements.txt
```

### 3. Khởi tạo database

```bash
flask db init
flask db migrate -m "Initial migration"
flask db upgrade
flask init-db
```

### 4. Chạy ứng dụng

```bash
python run.py
```

Truy cập: http://localhost:5000

## Tài khoản mặc định

- **Username:** admin
- **Password:** admin123

⚠️ **Quan trọng:** Hãy đổi mật khẩu sau khi đăng nhập lần đầu!

## Cấu trúc dự án

```
Quan_ly_doan_vien/
├── app/                    # Thư mục chính
│   ├── auth/              # Authentication
│   ├── admin/             # Admin panel
│   ├── chi_doan/          # Quản lý Chi đoàn
│   ├── doan_vien/         # Quản lý Đoàn viên
│   ├── hoat_dong/         # Quản lý Hoạt động
│   ├── danh_gia/          # Đánh giá - Xếp loại
│   ├── bao_cao/           # Báo cáo - Thống kê
│   ├── chatbot/           # Chatbot
│   ├── templates/         # HTML templates
│   └── static/            # CSS, JS, images
├── migrations/            # Database migrations
├── config.py             # Configuration
├── run.py               # Entry point
└── requirements.txt     # Dependencies
```

## Công nghệ sử dụng

- **Backend:** Flask, SQLAlchemy
- **Frontend:** Bootstrap 5, JavaScript
- **Database:** SQLite (dev), PostgreSQL (production)
- **AI Features:** OCR, QR Code, ML suggestions

## License

MIT License
