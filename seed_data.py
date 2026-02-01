"""
Script seeding dữ liệu mẫu cho hệ thống - PHIÊN BẢN ĐƠN GIẢN HÓA
Chạy: python seed_data.py
"""
import sys
import os
from datetime import datetime, timedelta, date, timezone
from random import choice, randint, sample

# Thêm thư mục gốc vào path
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from app import create_app, db
from app.models import User, ChiDoan, DoanVien, HoatDong, ThamGiaHoatDong, DanhGia

def clear_data():
    """Xóa dữ liệu cũ (trừ admin)"""
    print("🗑️  Xóa dữ liệu cũ...")
    try:
        DanhGia.query.delete()
        ThamGiaHoatDong.query.delete()
        HoatDong.query.delete()
        DoanVien.query.delete()
        ChiDoan.query.delete()
        User.query.filter(User.username != 'admin').delete()
        db.session.commit()
        print("✅ Đã xóa dữ liệu cũ")
    except Exception as e:
        db.session.rollback()
        print(f"⚠️  Lỗi khi xóa dữ liệu: {e}")

def seed_users():
    """Tạo users mẫu"""
    print("\n👥 Tạo users...")
    users_data = [
        ('canbo1', 'canbo1@qtu.edu.vn', 'Nguyễn Văn An', 'can_bo'),
        ('canbo2', 'canbo2@qtu.edu.vn', 'Trần Thị Bình', 'can_bo'),
        ('canbo3', 'canbo3@qtu.edu.vn', 'Lê Văn Cường', 'can_bo'),
    ]
    
    created_users = []
    for username, email, ho_ten, role in users_data:
        user = User()
        user.username = username
        user.email = email
        user.ho_ten = ho_ten
        user.role = role
        user.is_active = True
        user.set_password('123456')
        db.session.add(user)
        created_users.append(user)
    
    db.session.commit()
    print(f"✅ Đã tạo {len(created_users)} users")
    return created_users

def seed_chi_doan(users):
    """Tạo chi đoàn mẫu"""
    print("\n🏢 Tạo chi đoàn...")
    chi_doan_data = [
        ('CD-CNTT', 'Chi đoàn Công nghệ Thông tin', 'Công nghệ Thông tin'),
        ('CD-KT', 'Chi đoàn Kinh tế', 'Kinh tế'),
        ('CD-NN', 'Chi đoàn Ngoại ngữ', 'Ngoại ngữ'),
        ('CD-SP', 'Chi đoàn Sư phạm', 'Sư phạm'),
        ('CD-KHTN', 'Chi đoàn Khoa học Tự nhiên', 'Khoa học Tự nhiên'),
    ]
    
    created_chi_doan = []
    for i, (ma, ten, khoa) in enumerate(chi_doan_data):
        chi_doan = ChiDoan()
        chi_doan.ma_chi_doan = ma
        chi_doan.ten_chi_doan = ten
        chi_doan.khoa = khoa
        chi_doan.is_active = True
        
        db.session.add(chi_doan)
        db.session.flush()  # Để có ID
        
        # Gán cán bộ
        if users and i < len(users):
            chi_doan.can_bo_id = users[i].id
        
        created_chi_doan.append(chi_doan)
    
    db.session.commit()
    print(f"✅ Đã tạo {len(created_chi_doan)} chi đoàn")
    return created_chi_doan

def seed_doan_vien(chi_doan_list):
    """Tạo đoàn viên mẫu"""
    print("\n👨‍🎓 Tạo đoàn viên...")
    
    ho_list = ['Nguyễn', 'Trần', 'Lê', 'Phạm', 'Hoàng', 'Huỳnh', 'Phan', 'Vũ', 'Võ', 'Đặng']
    ten_dem_list = ['Văn', 'Thị', 'Minh', 'Hoàng', 'Thanh', 'Quốc', 'Hữu', 'Đức', 'Anh', 'Ngọc']
    ten_list = ['An', 'Bình', 'Cường', 'Dũng', 'Hà', 'Hương', 'Linh', 'Mai', 'Nam', 'Phương', 
                'Quân', 'Tâm', 'Thảo', 'Tuấn', 'Vy', 'Yến', 'Long', 'Khoa', 'Hiếu', 'Nhung']
    
    created_doan_vien = []
    for i in range(50):
        chi_doan = choice(chi_doan_list)
        ho = choice(ho_list)
        ten_dem = choice(ten_dem_list)
        ten = choice(ten_list)
        
        # Tạo ngày sinh (18-25 tuổi)
        ngay_sinh = date.today() - timedelta(days=randint(18*365, 25*365))
        ngay_vao_doan = date.today() - timedelta(days=randint(365, 1825))
        
        doan_vien = DoanVien()
        doan_vien.ma_doan_vien = f'DV{2024000 + i + 1}'
        doan_vien.ho_ten = f'{ho} {ten_dem} {ten}'
        doan_vien.ngay_sinh = ngay_sinh
        doan_vien.gioi_tinh = choice(['Nam', 'Nữ'])
        doan_vien.sdt = f'09{randint(10000000, 99999999)}'
        doan_vien.email = f'dv{i+1}@student.qtu.edu.vn'
        doan_vien.dia_chi = f'{randint(1, 500)} Đường {choice(["Trần Hưng Đạo", "Lê Lợi", "Nguyễn Huệ", "Hai Bà Trưng"])}, TP. Quảng Ngãi'
        doan_vien.chi_doan_id = chi_doan.id
        doan_vien.ngay_vao_doan = ngay_vao_doan
        doan_vien.trang_thai = 'Đang sinh hoạt'
        
        db.session.add(doan_vien)
        created_doan_vien.append(doan_vien)
    
    db.session.commit()
    print(f"✅ Đã tạo {len(created_doan_vien)} đoàn viên")
    return created_doan_vien

def seed_hoat_dong():
    """Tạo hoạt động mẫu"""
    print("\n📅 Tạo hoạt động...")
    
    hoat_dong_data = [
        ('Ngày hội Thanh niên sáng tạo', 'Triển lãm các dự án sáng tạo của sinh viên', 'Hội trường A', 5, -30),
        ('Hiến máu nhân đạo', 'Chương trình hiến máu tình nguyện vì cộng đồng', 'Bệnh viện Đa khoa', 3, -15),
        ('Tình nguyện mùa hè xanh', 'Hoạt động tình nguyện tại vùng cao', 'Huyện Đakrông', 10, -60),
        ('Học tập chuyên đề Bác Hồ', 'Sinh hoạt chuyên đề tư tưởng Hồ Chí Minh', 'Phòng họp B2', 2, -7),
        ('Tiếp sức mùa thi', 'Hỗ trợ thí sinh trong kỳ thi tốt nghiệp THPT', 'Các điểm thi', 4, 15),
        ('Ngày hội Văn hóa các dân tộc', 'Giới thiệu văn hóa, ẩm thực các dân tộc', 'Sân vận động', 3, 30),
        ('Hội thảo Kỹ năng mềm', 'Trang bị kỹ năng giao tiếp, làm việc nhóm', 'Hội trường C', 2, 45),
    ]
    
    created_hoat_dong = []
    for ten, mo_ta, dia_diem, diem, days_offset in hoat_dong_data:
        thoi_gian = datetime.now(timezone.utc) + timedelta(days=days_offset)
        
        hoat_dong = HoatDong()
        hoat_dong.ten_hoat_dong = ten
        hoat_dong.mo_ta = mo_ta
        hoat_dong.thoi_gian = thoi_gian
        hoat_dong.dia_diem = dia_diem
        hoat_dong.diem_tich_cuc = diem
        
        db.session.add(hoat_dong)
        created_hoat_dong.append(hoat_dong)
    
    db.session.commit()
    print(f"✅ Đã tạo {len(created_hoat_dong)} hoạt động")
    return created_hoat_dong

def seed_tham_gia(doan_vien_list, hoat_dong_list):
    """Tạo dữ liệu tham gia hoạt động"""
    print("\n✅ Tạo dữ liệu tham gia...")
    
    created_count = 0
    for hoat_dong in hoat_dong_list:
        # Chỉ tạo cho hoạt động đã qua
        if hoat_dong.thoi_gian < datetime.now(timezone.utc):
            # Chọn ngẫu nhiên 60-80% đoàn viên tham gia
            num_participants = randint(int(len(doan_vien_list) * 0.6), int(len(doan_vien_list) * 0.8))
            participants = sample(doan_vien_list, min(num_participants, len(doan_vien_list)))
            
            for doan_vien in participants:
                tham_gia = ThamGiaHoatDong()
                tham_gia.doan_vien_id = doan_vien.id
                tham_gia.hoat_dong_id = hoat_dong.id
                tham_gia.da_tham_gia = True
                tham_gia.check_in_time = hoat_dong.thoi_gian + timedelta(minutes=randint(-10, 30))
                
                db.session.add(tham_gia)
                created_count += 1
    
    db.session.commit()
    print(f"✅ Đã tạo {created_count} bản ghi tham gia")

def seed_danh_gia(doan_vien_list):
    """Tạo đánh giá mẫu"""
    print("\n⭐ Tạo đánh giá...")
    
    xep_loai_list = ['Xuất sắc', 'Tốt', 'Khá', 'Trung bình']
    
    created_count = 0
    for doan_vien in doan_vien_list[:30]:  # Chỉ tạo cho 30 đoàn viên đầu
        so_hoat_dong = randint(5, 15)
        diem_tc = so_hoat_dong * randint(2, 5)
        
        danh_gia = DanhGia()
        danh_gia.doan_vien_id = doan_vien.id
        danh_gia.hoc_ky = 'HK1'
        danh_gia.nam_hoc = '2023-2024'
        danh_gia.so_hoat_dong_tham_gia = so_hoat_dong
        danh_gia.tong_diem_tich_cuc = diem_tc
        danh_gia.xep_loai_ai = choice(xep_loai_list)
        danh_gia.xep_loai_cuoi = choice(xep_loai_list)
        danh_gia.nhan_xet = 'Đoàn viên tích cực tham gia các hoạt động của chi đoàn và nhà trường.'
        
        db.session.add(danh_gia)
        created_count += 1
    
    db.session.commit()
    print(f"✅ Đã tạo {created_count} đánh giá")

def main():
    """Chạy seeding"""
    print("=" * 60)
    print("🌱 BẮT ĐẦU SEEDING DỮ LIỆU")
    print("=" * 60)
    
    app = create_app('development')
    
    with app.app_context():
        try:
            # Xóa dữ liệu cũ
            clear_data()
            
            # Tạo dữ liệu mới
            users = seed_users()
            chi_doan_list = seed_chi_doan(users)
            doan_vien_list = seed_doan_vien(chi_doan_list)
            hoat_dong_list = seed_hoat_dong()
            seed_tham_gia(doan_vien_list, hoat_dong_list)
            seed_danh_gia(doan_vien_list)
            
            print("\n" + "=" * 60)
            print("🎉 HOÀN THÀNH SEEDING!")
            print("=" * 60)
            print("\n📊 Tổng kết:")
            print(f"   - Users: {len(users)} cán bộ")
            print(f"   - Chi đoàn: {len(chi_doan_list)}")
            print(f"   - Đoàn viên: {len(doan_vien_list)}")
            print(f"   - Hoạt động: {len(hoat_dong_list)}")
            print("\n🔐 Tài khoản test:")
            print("   - Admin: admin / admin123")
            print("   - Cán bộ: canbo1 / 123456")
            print("   - Cán bộ: canbo2 / 123456")
            print("   - Cán bộ: canbo3 / 123456")
            print("\n✅ Bạn có thể đăng nhập và test các tính năng ngay!")
            
        except Exception as e:
            print(f"\n❌ LỖI: {e}")
            import traceback
            traceback.print_exc()
            db.session.rollback()

if __name__ == '__main__':
    main()
