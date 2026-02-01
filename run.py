"""
Entry point cho ứng dụng Flask
Chạy file này để khởi động server: python run.py
"""
import os
from app import create_app, db
from app.models import User, ChiDoan, DoanVien, HoatDong, ThamGiaHoatDong, DanhGia, LichSuChuyenDoan

# Lấy config từ environment variable hoặc dùng default
config_name = os.environ.get('FLASK_ENV') or 'development'
app = create_app(config_name)


@app.shell_context_processor
def make_shell_context():
    """
    Tạo context cho Flask shell
    Sử dụng: flask shell
    Các model sẽ tự động import sẵn
    """
    return {
        'db': db,
        'User': User,
        'ChiDoan': ChiDoan,
        'DoanVien': DoanVien,
        'HoatDong': HoatDong,
        'ThamGiaHoatDong': ThamGiaHoatDong,
        'DanhGia': DanhGia,
        'LichSuChuyenDoan': LichSuChuyenDoan
    }


@app.cli.command()
def init_db():
    """
    Khởi tạo database và tạo admin user mặc định
    Sử dụng: flask init-db
    """
    db.create_all()
    
    # Kiểm tra xem đã có admin chưa
    admin = User.query.filter_by(username='admin').first()
    if not admin:
        admin = User(
            username='admin',
            email='admin@quangtrunguniversity.edu.vn',
            ho_ten='Administrator',
            role='admin'
        )
        admin.set_password('admin123')  # Đổi mật khẩu này trong production!
        db.session.add(admin)
        db.session.commit()
        print('✅ Database initialized!')
        print('✅ Admin user created:')
        print('   Username: admin')
        print('   Password: admin123')
        print('   ⚠️  Hãy đổi mật khẩu sau khi đăng nhập!')
    else:
        print('ℹ️  Database already initialized.')


@app.cli.command()
def create_sample_data():
    """
    Tạo dữ liệu mẫu để test
    Sử dụng: flask create-sample-data
    """
    from datetime import datetime, date
    
    # Tạo cán bộ
    can_bo = User.query.filter_by(username='canbo1').first()
    if not can_bo:
        can_bo = User(
            username='canbo1',
            email='canbo1@quangtrunguniversity.edu.vn',
            ho_ten='Nguyễn Văn A',
            role='can_bo'
        )
        can_bo.set_password('canbo123')
        db.session.add(can_bo)
        db.session.commit()
    
    # Tạo chi đoàn
    chi_doan = ChiDoan.query.filter_by(ma_chi_doan='CD001').first()
    if not chi_doan:
        chi_doan = ChiDoan(
            ten_chi_doan='Chi đoàn Công nghệ thông tin K21',
            ma_chi_doan='CD001',
            mo_ta='Chi đoàn sinh viên ngành CNTT khóa 21',
            can_bo_id=can_bo.id
        )
        db.session.add(chi_doan)
        db.session.commit()
    
    # Tạo đoàn viên mẫu
    doan_vien = DoanVien.query.filter_by(ma_doan_vien='DV001').first()
    if not doan_vien:
        doan_vien = DoanVien(
            ma_doan_vien='DV001',
            ho_ten='Trần Thị B',
            ngay_sinh=date(2003, 5, 15),
            gioi_tinh='Nữ',
            sdt='0901234567',
            email='trantb@student.qtu.edu.vn',
            chi_doan_id=chi_doan.id,
            ngay_vao_doan=date(2018, 5, 19),
            noi_vao_doan='THPT Quang Trung',
            trang_thai='Đang sinh hoạt'
        )
        db.session.add(doan_vien)
        db.session.commit()
    
    # Tạo hoạt động mẫu
    hoat_dong = HoatDong.query.filter_by(id=1).first()
    if not hoat_dong:
        hoat_dong = HoatDong(
            ten_hoat_dong='Sinh hoạt tháng 2/2026',
            mo_ta='Sinh hoạt định kỳ tháng 2',
            thoi_gian=datetime(2026, 2, 15, 14, 0),
            dia_diem='Hội trường A',
            diem_tich_cuc=2,
            created_by=can_bo.id
        )
        db.session.add(hoat_dong)
        db.session.commit()
    
    print('✅ Sample data created successfully!')


if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
