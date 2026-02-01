"""
Script để tạo admin user trong database mới
"""
import sys
import os

# Thêm thư mục gốc vào path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from werkzeug.security import generate_password_hash
import sqlite3

# Kết nối database ở thư mục gốc
db_path = os.path.join(os.path.dirname(__file__), 'doan_vien.db')
print(f"Connecting to: {db_path}")

conn = sqlite3.connect(db_path)
cursor = conn.cursor()

# Kiểm tra xem đã có admin chưa
cursor.execute("SELECT * FROM users WHERE username = 'admin'")
existing = cursor.fetchone()

if existing:
    print('✅ Admin user đã tồn tại!')
    print(f'   ID: {existing[0]}')
    print(f'   Username: {existing[1]}')
    print(f'   Email: {existing[2]}')
else:
    # Tạo password hash
    password_hash = generate_password_hash('admin123')
    
    # Insert admin user
    cursor.execute("""
        INSERT INTO users (username, email, password_hash, ho_ten, role, is_active)
        VALUES (?, ?, ?, ?, ?, ?)
    """, ('admin', 'admin@quangtrunguniversity.edu.vn', password_hash, 'Administrator', 'admin', 1))
    
    conn.commit()
    print('✅ Đã tạo admin user thành công!')
    print('   Username: admin')
    print('   Password: admin123')
    print('   ⚠️  Hãy đổi mật khẩu sau khi đăng nhập!')

# Hiển thị tất cả users
print('\n📋 Danh sách tất cả users:')
cursor.execute("SELECT id, username, email, role FROM users")
for row in cursor.fetchall():
    print(f'   - {row[1]} ({row[3]}) - {row[2]}')

conn.close()
