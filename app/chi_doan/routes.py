"""
Chi Đoàn Routes
CRUD operations cho Chi đoàn
"""
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.chi_doan import bp
from app.models import ChiDoan, User


@bp.route('/')
@login_required
def index():
    """Danh sách chi đoàn"""
    page = request.args.get('page', 1, type=int)
    chi_doan_list = ChiDoan.query.filter_by(is_active=True).order_by(
        ChiDoan.ten_chi_doan
    ).paginate(page=page, per_page=20, error_out=False)
    
    return render_template('chi_doan/index.html',
                         title='Quản lý Chi đoàn',
                         chi_doan_list=chi_doan_list)


@bp.route('/<int:id>')
@login_required
def detail(id):
    """Chi tiết chi đoàn"""
    chi_doan = ChiDoan.query.get_or_404(id)
    
    # Lấy danh sách đoàn viên
    doan_vien_list = chi_doan.doan_vien.filter_by(
        trang_thai='Đang sinh hoạt'
    ).order_by('ho_ten').all()
    
    return render_template('chi_doan/detail.html',
                         title=chi_doan.ten_chi_doan,
                         chi_doan=chi_doan,
                         doan_vien_list=doan_vien_list)


@bp.route('/create')
@login_required
def create():
    """Tạo chi đoàn mới"""
    flash('Chức năng đang phát triển!', 'info')
    return redirect(url_for('chi_doan.index'))


@bp.route('/<int:id>/edit')
@login_required
def edit(id):
    """Sửa chi đoàn"""
    flash('Chức năng đang phát triển!', 'info')
    return redirect(url_for('chi_doan.index'))
