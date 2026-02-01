"""
Test admin login
"""
from werkzeug.security import check_password_hash
import sqlite3

conn = sqlite3.connect('doan_vien.db')
cursor = conn.cursor()

cursor.execute('SELECT username, password_hash, is_active FROM users WHERE username=?', ('admin',))
row = cursor.fetchone()

if row:
    username, password_hash, is_active = row
    print(f'✅ Found user: {username}')
    print(f'   Active: {is_active}')
    print(f'   Password hash exists: {bool(password_hash)}')
    
    # Test password
    test_passwords = ['admin123', 'Admin123', 'ADMIN123']
    for pwd in test_passwords:
        result = check_password_hash(password_hash, pwd)
        print(f'   Password "{pwd}": {"✅ CORRECT" if result else "❌ Wrong"}')
else:
    print('❌ Admin user not found!')

conn.close()
