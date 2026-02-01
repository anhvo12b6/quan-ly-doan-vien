"""
Database Models
Định nghĩa các bảng trong database
"""
from datetime import datetime, timezone
from app import db, login_manager
from flask_login import UserMixin
from werkzeug.security import generate_password_hash, check_password_hash


@login_manager.user_loader
def load_user(user_id):
    """Load user by ID cho Flask-Login"""
    return User.query.get(int(user_id))


class User(UserMixin, db.Model):
    """
    Model cho người dùng hệ thống (Admin, Cán bộ)
    """
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(64), unique=True, nullable=False, index=True)
    email = db.Column(db.String(120), unique=True, nullable=False, index=True)
    password_hash = db.Column(db.String(256), nullable=False)
    ho_ten = db.Column(db.String(100), nullable=False)
    role = db.Column(db.String(20), default='can_bo')  # admin, can_bo
    is_active = db.Column(db.Boolean, default=True)
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Relationships
    chi_doan_phu_trach = db.relationship('ChiDoan', backref='can_bo', lazy='dynamic')
    
    def set_password(self, password):
        """Hash và lưu mật khẩu"""
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        """Kiểm tra mật khẩu"""
        return check_password_hash(self.password_hash, password)
    
    def __repr__(self):
        return f'<User {self.username}>'


class ChiDoan(db.Model):
    """
    Model cho Chi đoàn
    """
    __tablename__ = 'chi_doan'
    
    id = db.Column(db.Integer, primary_key=True)
    ten_chi_doan = db.Column(db.String(200), nullable=False)
    ma_chi_doan = db.Column(db.String(50), unique=True, nullable=False, index=True)
    mo_ta = db.Column(db.Text)
    can_bo_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    is_active = db.Column(db.Boolean, default=True)
    
    # Relationships
    doan_vien = db.relationship('DoanVien', backref='chi_doan', lazy='dynamic')
    
    def __repr__(self):
        return f'<ChiDoan {self.ten_chi_doan}>'
    
    @property
    def so_doan_vien(self):
        """Đếm số đoàn viên trong chi đoàn"""
        return self.doan_vien.filter_by(trang_thai='Đang sinh hoạt').count()


class DoanVien(db.Model):
    """
    Model cho Đoàn viên
    """
    __tablename__ = 'doan_vien'
    
    id = db.Column(db.Integer, primary_key=True)
    ma_doan_vien = db.Column(db.String(50), unique=True, nullable=False, index=True)
    ho_ten = db.Column(db.String(100), nullable=False)
    ngay_sinh = db.Column(db.Date, nullable=False)
    gioi_tinh = db.Column(db.String(10))  # Nam, Nữ
    sdt = db.Column(db.String(15))
    email = db.Column(db.String(120))
    dia_chi = db.Column(db.Text)
    
    # Thông tin đoàn
    chi_doan_id = db.Column(db.Integer, db.ForeignKey('chi_doan.id'))
    ngay_vao_doan = db.Column(db.Date)
    noi_vao_doan = db.Column(db.String(200))
    
    # Trạng thái
    trang_thai = db.Column(db.String(50), default='Đang sinh hoạt')
    # Đang sinh hoạt, Tạm dừng, Đã chuyển đi, Đã ra đoàn
    
    # Ảnh đại diện
    avatar = db.Column(db.String(200))
    
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    updated_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc), onupdate=lambda: datetime.now(timezone.utc))
    
    # Relationships
    tham_gia = db.relationship('ThamGiaHoatDong', backref='doan_vien', lazy='dynamic')
    danh_gia = db.relationship('DanhGia', backref='doan_vien', lazy='dynamic')
    lich_su = db.relationship('LichSuChuyenDoan', 
                             foreign_keys='LichSuChuyenDoan.doan_vien_id',
                             backref='doan_vien', lazy='dynamic')
    
    def __repr__(self):
        return f'<DoanVien {self.ho_ten}>'
    
    @property
    def tuoi(self):
        """Tính tuổi từ ngày sinh"""
        from datetime import date
        today = date.today()
        return today.year - self.ngay_sinh.year - ((today.month, today.day) < (self.ngay_sinh.month, self.ngay_sinh.day))


class HoatDong(db.Model):
    """
    Model cho Hoạt động
    """
    __tablename__ = 'hoat_dong'
    
    id = db.Column(db.Integer, primary_key=True)
    ten_hoat_dong = db.Column(db.String(200), nullable=False)
    mo_ta = db.Column(db.Text)
    thoi_gian = db.Column(db.DateTime, nullable=False)
    dia_diem = db.Column(db.String(200))
    diem_tich_cuc = db.Column(db.Integer, default=1)
    
    # QR Code cho check-in
    qr_code = db.Column(db.String(200))
    
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    # Relationships
    tham_gia = db.relationship('ThamGiaHoatDong', backref='hoat_dong', lazy='dynamic')
    
    def __repr__(self):
        return f'<HoatDong {self.ten_hoat_dong}>'
    
    @property
    def so_nguoi_tham_gia(self):
        """Đếm số người đã tham gia"""
        return self.tham_gia.filter_by(da_tham_gia=True).count()
    
    @property
    def so_nguoi_dang_ky(self):
        """Đếm số người đăng ký"""
        return self.tham_gia.count()


class ThamGiaHoatDong(db.Model):
    """
    Model cho việc tham gia hoạt động (Many-to-Many relationship)
    """
    __tablename__ = 'tham_gia_hoat_dong'
    
    id = db.Column(db.Integer, primary_key=True)
    doan_vien_id = db.Column(db.Integer, db.ForeignKey('doan_vien.id'), nullable=False)
    hoat_dong_id = db.Column(db.Integer, db.ForeignKey('hoat_dong.id'), nullable=False)
    
    # Check-in
    da_tham_gia = db.Column(db.Boolean, default=False)
    check_in_time = db.Column(db.DateTime)
    ghi_chu = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Unique constraint: một đoàn viên chỉ đăng ký một lần cho một hoạt động
    __table_args__ = (db.UniqueConstraint('doan_vien_id', 'hoat_dong_id', name='unique_tham_gia'),)
    
    def __repr__(self):
        return f'<ThamGia DV:{self.doan_vien_id} HD:{self.hoat_dong_id}>'


class DanhGia(db.Model):
    """
    Model cho đánh giá xếp loại đoàn viên
    """
    __tablename__ = 'danh_gia'
    
    id = db.Column(db.Integer, primary_key=True)
    doan_vien_id = db.Column(db.Integer, db.ForeignKey('doan_vien.id'), nullable=False)
    
    # Kỳ đánh giá
    hoc_ky = db.Column(db.String(10))  # HK1, HK2
    nam_hoc = db.Column(db.String(20))  # 2023-2024
    
    # Xếp loại
    xep_loai_ai = db.Column(db.String(50))  # Gợi ý từ AI
    xep_loai_cuoi = db.Column(db.String(50))  # Xuất sắc, Tốt, Khá, Trung bình, Yếu
    
    # Chi tiết
    so_hoat_dong_tham_gia = db.Column(db.Integer, default=0)
    tong_diem_tich_cuc = db.Column(db.Integer, default=0)
    nhan_xet = db.Column(db.Text)
    
    # Người đánh giá
    nguoi_danh_gia_id = db.Column(db.Integer, db.ForeignKey('users.id'))
    ngay_danh_gia = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    
    # Unique constraint: một đoàn viên chỉ có một đánh giá cho mỗi học kỳ
    __table_args__ = (db.UniqueConstraint('doan_vien_id', 'hoc_ky', 'nam_hoc', name='unique_danh_gia'),)
    
    def __repr__(self):
        return f'<DanhGia {self.doan_vien_id} - {self.hoc_ky}/{self.nam_hoc}>'


class LichSuChuyenDoan(db.Model):
    """
    Model cho lịch sử chuyển chi đoàn
    """
    __tablename__ = 'lich_su_chuyen_doan'
    
    id = db.Column(db.Integer, primary_key=True)
    doan_vien_id = db.Column(db.Integer, db.ForeignKey('doan_vien.id'), nullable=False)
    chi_doan_cu_id = db.Column(db.Integer, db.ForeignKey('chi_doan.id'))
    chi_doan_moi_id = db.Column(db.Integer, db.ForeignKey('chi_doan.id'))
    ngay_chuyen = db.Column(db.Date, nullable=False)
    ly_do = db.Column(db.Text)
    
    created_at = db.Column(db.DateTime, default=lambda: datetime.now(timezone.utc))
    created_by = db.Column(db.Integer, db.ForeignKey('users.id'))
    
    # Relationships
    chi_doan_cu = db.relationship('ChiDoan', foreign_keys=[chi_doan_cu_id])
    chi_doan_moi = db.relationship('ChiDoan', foreign_keys=[chi_doan_moi_id])
    
    def __repr__(self):
        return f'<LichSu DV:{self.doan_vien_id}>'
