"""
Hoạt động Routes
Quản lý hoạt động, đăng ký, check-in
"""
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from datetime import datetime
from app import db
from app.hoat_dong import bp
from app.models import HoatDong, ThamGiaHoatDong, DoanVien


@bp.route('/')
@login_required
def index():
    """Danh sách hoạt động"""
    page = request.args.get('page', 1, type=int)
    filter_type = request.args.get('filter', 'all', type=str)
    
    query = HoatDong.query
    
    # Filter
    now = datetime.now()
    if filter_type == 'upcoming':
        query = query.filter(HoatDong.thoi_gian >= now)
    elif filter_type == 'past':
        query = query.filter(HoatDong.thoi_gian < now)
    
    hoat_dong_list = query.order_by(HoatDong.thoi_gian.desc()).all()
    
    return render_template('hoat_dong/index.html',
                         title='Quản lý Hoạt động',
                         hoat_dong_list=hoat_dong_list,
                         filter_type=filter_type)


@bp.route('/<int:id>')
@login_required
def detail(id):
    """Chi tiết hoạt động"""
    hoat_dong = HoatDong.query.get_or_404(id)
    
    # Danh sách đã tham gia
    tham_gia_list = hoat_dong.tham_gia.all()
    
    return render_template('hoat_dong/detail.html',
                         title=hoat_dong.ten_hoat_dong,
                         hoat_dong=hoat_dong,
                         tham_gia_list=tham_gia_list)


@bp.route('/create')
@login_required
def create():
    """Tạo hoạt động mới"""
    flash('Chức năng đang phát triển!', 'info')
    return redirect(url_for('hoat_dong.index'))


@bp.route('/<int:id>/edit')
@login_required
def edit(id):
    """Sửa hoạt động"""
    flash('Chức năng đang phát triển!', 'info')
    return redirect(url_for('hoat_dong.index'))


@bp.route('/<int:id>/checkin')
@login_required
def checkin(id):
    """Check-in hoạt động"""
    flash('Chức năng đang phát triển!', 'info')
    return redirect(url_for('hoat_dong.detail', id=id))
