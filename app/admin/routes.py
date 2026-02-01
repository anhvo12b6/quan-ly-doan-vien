"""
Admin Routes
Quản lý users, phân quyền
"""
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from functools import wraps
from app import db
from app.admin import bp
from app.models import User


def admin_required(f):
    """
    Decorator để yêu cầu quyền admin
    """
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not current_user.is_authenticated or current_user.role != 'admin':
            flash('Bạn không có quyền truy cập trang này!', 'danger')
            return redirect(url_for('main.index'))
        return f(*args, **kwargs)
    return decorated_function


@bp.route('/users')
@login_required
@admin_required
def users():
    """Danh sách users"""
    page = request.args.get('page', 1, type=int)
    users = User.query.order_by(User.created_at.desc()).paginate(
        page=page, per_page=20, error_out=False
    )
    return render_template('admin/users.html', 
                         title='Quản lý người dùng',
                         users=users)


@bp.route('/users/<int:user_id>/toggle-active')
@login_required
@admin_required
def toggle_user_active(user_id):
    """Kích hoạt / vô hiệu hóa user"""
    user = User.query.get_or_404(user_id)
    
    # Không cho phép vô hiệu hóa chính mình
    if user.id == current_user.id:
        flash('Bạn không thể vô hiệu hóa tài khoản của chính mình!', 'warning')
        return redirect(url_for('admin.users'))
    
    user.is_active = not user.is_active
    db.session.commit()
    
    status = 'kích hoạt' if user.is_active else 'vô hiệu hóa'
    flash(f'Đã {status} tài khoản {user.username}!', 'success')
    
    return redirect(url_for('admin.users'))


@bp.route('/users/<int:user_id>/delete', methods=['POST'])
@login_required
@admin_required
def delete_user(user_id):
    """Xóa user"""
    user = User.query.get_or_404(user_id)
    
    # Không cho phép xóa chính mình
    if user.id == current_user.id:
        flash('Bạn không thể xóa tài khoản của chính mình!', 'warning')
        return redirect(url_for('admin.users'))
    
    username = user.username
    db.session.delete(user)
    db.session.commit()
    
    flash(f'Đã xóa tài khoản {username}!', 'success')
    return redirect(url_for('admin.users'))


@bp.route('/system-info')
@login_required
@admin_required
def system_info():
    """Thông tin hệ thống"""
    from app.models import ChiDoan, DoanVien, HoatDong
    
    info = {
        'total_users': User.query.count(),
        'total_chi_doan': ChiDoan.query.count(),
        'total_doan_vien': DoanVien.query.count(),
        'total_hoat_dong': HoatDong.query.count(),
    }
    
    return render_template('admin/system_info.html',
                         title='Thông tin hệ thống',
                         info=info)
