"""
Main Routes
Các route cho trang chủ và dashboard
"""
from flask import render_template, redirect, url_for
from flask_login import login_required, current_user
from app.main import bp
from app.models import DoanVien, ChiDoan, HoatDong, User
from app import db


@bp.route('/')
@bp.route('/index')
@login_required
def index():
    """Trang chủ / Dashboard"""
    
    # Thống kê tổng quan
    stats = {
        'tong_doan_vien': DoanVien.query.filter_by(trang_thai='Đang sinh hoạt').count(),
        'tong_chi_doan': ChiDoan.query.filter_by(is_active=True).count(),
        'tong_hoat_dong': HoatDong.query.count(),
        'tong_can_bo': User.query.filter_by(role='can_bo').count(),
    }
    
    # Hoạt động sắp tới
    from datetime import datetime
    upcoming_activities = HoatDong.query.filter(
        HoatDong.thoi_gian >= datetime.now()
    ).order_by(HoatDong.thoi_gian).limit(5).all()
    
    # Đoàn viên mới nhất
    recent_members = DoanVien.query.order_by(
        DoanVien.created_at.desc()
    ).limit(5).all()
    
    return render_template('main/index.html',
                         title='Trang chủ',
                         stats=stats,
                         upcoming_activities=upcoming_activities,
                         recent_members=recent_members)


@bp.route('/about')
def about():
    """Trang giới thiệu"""
    return render_template('main/about.html', title='Giới thiệu')
