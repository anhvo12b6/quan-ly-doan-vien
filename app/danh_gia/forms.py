"""
Đánh giá Forms
Forms cho đánh giá, xếp loại đoàn viên
"""
from flask_wtf import FlaskForm
from wtforms import StringField, TextAreaField, IntegerField, SelectField, HiddenField
from wtforms.validators import DataRequired, Optional, NumberRange


class DanhGiaForm(FlaskForm):
    """Form đánh giá đoàn viên"""
    doan_vien_id = SelectField('Đoàn viên', coerce=int, validators=[DataRequired()])
    hoc_ky = SelectField('Học kỳ', 
                        choices=[('HK1', 'Học kỳ 1'), ('HK2', 'Học kỳ 2'), ('HK3', 'Học kỳ 3')],
                        validators=[DataRequired()])
    nam_hoc = StringField('Năm học', validators=[DataRequired()])
    
    so_hoat_dong_tham_gia = IntegerField('Số hoạt động tham gia', 
                                         validators=[DataRequired(), NumberRange(min=0)])
    tong_diem_tich_cuc = IntegerField('Tổng điểm tích cực',
                                      validators=[DataRequired(), NumberRange(min=0)])
    
    xep_loai_ai = SelectField('Xếp loại AI (gợi ý)',
                             choices=[('', '-- Chưa có --'),
                                    ('Xuất sắc', 'Xuất sắc'),
                                    ('Tốt', 'Tốt'),
                                    ('Khá', 'Khá'),
                                    ('Trung bình', 'Trung bình'),
                                    ('Yếu', 'Yếu')],
                             validators=[Optional()])
    
    xep_loai_cuoi = SelectField('Xếp loại cuối cùng',
                               choices=[('', '-- Chọn xếp loại --'),
                                      ('Xuất sắc', 'Xuất sắc'),
                                      ('Tốt', 'Tốt'),
                                      ('Khá', 'Khá'),
                                      ('Trung bình', 'Trung bình'),
                                      ('Yếu', 'Yếu')],
                               validators=[DataRequired()])
    
    nhan_xet = TextAreaField('Nhận xét', validators=[Optional()])


class AutoDanhGiaForm(FlaskForm):
    """Form tự động đánh giá cho nhiều đoàn viên"""
    hoc_ky = SelectField('Học kỳ',
                        choices=[('HK1', 'Học kỳ 1'), ('HK2', 'Học kỳ 2'), ('HK3', 'Học kỳ 3')],
                        validators=[DataRequired()])
    nam_hoc = StringField('Năm học', validators=[DataRequired()])
    chi_doan_id = SelectField('Chi đoàn', coerce=int, validators=[Optional()])
