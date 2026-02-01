"""
Authentication Routes
Xử lý đăng nhập, đăng xuất, đổi mật khẩu
"""
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_user, logout_user, current_user, login_required
from app import db
from app.auth import bp
from app.auth.forms import LoginForm, RegisterForm, ChangePasswordForm
from app.models import User


@bp.route('/login', methods=['GET', 'POST'])
def login():
    """Đăng nhập"""
    # Nếu đã đăng nhập rồi thì redirect về trang chủ
    if current_user.is_authenticated:
        return redirect(url_for('main.index'))
    
    form = LoginForm()
    if form.validate_on_submit():
        # Tìm user theo username
        user = User.query.filter_by(username=form.username.data).first()
        
        # Kiểm tra user tồn tại và mật khẩu đúng
        if user and user.check_password(form.password.data):
            # Kiểm tra tài khoản có active không
            if not user.is_active:
                flash('Tài khoản đã bị vô hiệu hóa!', 'danger')
                return redirect(url_for('auth.login'))
            
            # Đăng nhập
            login_user(user, remember=form.remember_me.data)
            flash(f'Chào mừng {user.ho_ten}!', 'success')
            
            # Redirect về trang trước đó hoặc trang chủ
            next_page = request.args.get('next')
            if next_page:
                return redirect(next_page)
            return redirect(url_for('main.index'))
        else:
            flash('Tên đăng nhập hoặc mật khẩu không đúng!', 'danger')
    
    return render_template('auth/login.html', title='Đăng nhập', form=form)


@bp.route('/logout')
@login_required
def logout():
    """Đăng xuất"""
    logout_user()
    flash('Đã đăng xuất thành công!', 'info')
    return redirect(url_for('auth.login'))


@bp.route('/register', methods=['GET', 'POST'])
@login_required
def register():
    """
    Đăng ký tài khoản mới
    Chỉ admin mới được phép tạo tài khoản
    """
    # Kiểm tra quyền admin
    if current_user.role != 'admin':
        flash('Bạn không có quyền truy cập chức năng này!', 'danger')
        return redirect(url_for('main.index'))
    
    form = RegisterForm()
    if form.validate_on_submit():
        # Tạo user mới
        user = User(
            username=form.username.data,
            email=form.email.data,
            ho_ten=form.ho_ten.data,
            role=form.role.data
        )
        user.set_password(form.password.data)
        
        # Lưu vào database
        db.session.add(user)
        db.session.commit()
        
        flash(f'Tài khoản {user.username} đã được tạo thành công!', 'success')
        return redirect(url_for('admin.users'))
    
    return render_template('auth/register.html', title='Tạo tài khoản', form=form)


@bp.route('/change-password', methods=['GET', 'POST'])
@login_required
def change_password():
    """Đổi mật khẩu"""
    form = ChangePasswordForm()
    
    if form.validate_on_submit():
        # Kiểm tra mật khẩu cũ
        if not current_user.check_password(form.old_password.data):
            flash('Mật khẩu cũ không đúng!', 'danger')
            return redirect(url_for('auth.change_password'))
        
        # Đổi mật khẩu mới
        current_user.set_password(form.new_password.data)
        db.session.commit()
        
        flash('Đổi mật khẩu thành công!', 'success')
        return redirect(url_for('main.index'))
    
    return render_template('auth/change_password.html', 
                         title='Đổi mật khẩu', 
                         form=form)
