"""
Authentication Forms
Forms cho đăng nhập, đăng ký
"""
from flask_wtf import FlaskForm
from wtforms import StringField, PasswordField, BooleanField, SelectField, SubmitField
from wtforms.validators import DataRequired, Email, EqualTo, ValidationError, Length
from app.models import User


class LoginForm(FlaskForm):
    """Form đăng nhập"""
    username = StringField('Tên đăng nhập', validators=[DataRequired(message='Vui lòng nhập tên đăng nhập')])
    password = PasswordField('Mật khẩu', validators=[DataRequired(message='Vui lòng nhập mật khẩu')])
    remember_me = BooleanField('Ghi nhớ đăng nhập')
    submit = SubmitField('Đăng nhập')


class RegisterForm(FlaskForm):
    """Form đăng ký tài khoản mới"""
    username = StringField('Tên đăng nhập', 
                          validators=[DataRequired(), Length(min=3, max=64)])
    email = StringField('Email', 
                       validators=[DataRequired(), Email(message='Email không hợp lệ')])
    ho_ten = StringField('Họ và tên', 
                        validators=[DataRequired(), Length(min=3, max=100)])
    role = SelectField('Vai trò', 
                      choices=[('can_bo', 'Cán bộ'), ('admin', 'Admin')],
                      default='can_bo')
    password = PasswordField('Mật khẩu', 
                           validators=[DataRequired(), Length(min=6)])
    password2 = PasswordField('Nhập lại mật khẩu', 
                             validators=[DataRequired(), 
                                       EqualTo('password', message='Mật khẩu không khớp')])
    submit = SubmitField('Tạo tài khoản')
    
    def validate_username(self, username):
        """Kiểm tra username đã tồn tại chưa"""
        user = User.query.filter_by(username=username.data).first()
        if user:
            raise ValidationError('Tên đăng nhập đã tồn tại!')
    
    def validate_email(self, email):
        """Kiểm tra email đã được sử dụng chưa"""
        user = User.query.filter_by(email=email.data).first()
        if user:
            raise ValidationError('Email đã được sử dụng!')


class ChangePasswordForm(FlaskForm):
    """Form đổi mật khẩu"""
    old_password = PasswordField('Mật khẩu cũ', validators=[DataRequired()])
    new_password = PasswordField('Mật khẩu mới', 
                                validators=[DataRequired(), Length(min=6)])
    new_password2 = PasswordField('Nhập lại mật khẩu mới', 
                                 validators=[DataRequired(), 
                                           EqualTo('new_password', message='Mật khẩu không khớp')])
    submit = SubmitField('Đổi mật khẩu')
