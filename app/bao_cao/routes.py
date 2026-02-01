"""
Báo cáo Routes
Thống kê, báo cáo, xuất Excel/PDF
"""
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.bao_cao import bp
from app.models import DoanVien, ChiDoan, HoatDong, DanhGia, User


@bp.route('/')
@login_required
def index():
    """Dashboard báo cáo thống kê"""
    
    # Thống kê tổng quan
    stats = {
        'total_doan_vien': DoanVien.query.filter_by(trang_thai='Đang sinh hoạt').count(),
        'total_chi_doan': ChiDoan.query.filter_by(is_active=True).count(),
        'total_hoat_dong': HoatDong.query.count(),
        'total_can_bo': User.query.filter_by(role='can_bo').count()
    }
    
    # Thống kê theo chi đoàn
    chi_doan_stats = []
    for chi_doan in ChiDoan.query.filter_by(is_active=True).all():
        chi_doan_stats.append({
            'id': chi_doan.id,
            'ten_chi_doan': chi_doan.ten_chi_doan,
            'so_doan_vien': chi_doan.so_doan_vien,
            'dang_sinh_hoat': chi_doan.doan_vien.filter_by(trang_thai='Đang sinh hoạt').count(),
            'tam_dung': chi_doan.doan_vien.filter(DoanVien.trang_thai != 'Đang sinh hoạt').count(),
            'can_bo': chi_doan.can_bo
        })
    
    return render_template('bao_cao/index.html',
                         title='Báo cáo - Thống kê',
                         stats=stats,
                         chi_doan_stats=chi_doan_stats)


@bp.route('/chi-doan/<int:id>')
@login_required
def chi_doan_detail(id):
    """Chi tiết thống kê chi đoàn"""
    flash('Chức năng đang phát triển!', 'info')
    return redirect(url_for('bao_cao.index'))


@bp.route('/export-excel')
@login_required
def export_excel():
    """Xuất báo cáo Excel"""
    flash('Chức năng xuất Excel đang phát triển!', 'info')
    return redirect(url_for('bao_cao.index'))


@bp.route('/export-pdf')
@login_required
def export_pdf():
    """Xuất báo cáo PDF"""
    flash('Chức năng xuất PDF đang phát triển!', 'info')
    return redirect(url_for('bao_cao.index'))


@bp.route('/export-by-term')
@login_required
def export_by_term():
    """Xuất báo cáo theo kỳ"""
    hoc_ky = request.args.get('hoc_ky')
    nam_hoc = request.args.get('nam_hoc')
    flash(f'Chức năng xuất báo cáo {hoc_ky} {nam_hoc} đang phát triển!', 'info')
    return redirect(url_for('bao_cao.index'))
