"""
Utility functions
Các hàm tiện ích dùng chung
"""
import os
from werkzeug.utils import secure_filename
from flask import current_app


def allowed_file(filename):
    """
    Kiểm tra file có extension hợp lệ không
    
    Args:
        filename: Tên file
    
    Returns:
        True nếu hợp lệ, False nếu không
    """
    return '.' in filename and \
           filename.rsplit('.', 1)[1].lower() in current_app.config['ALLOWED_EXTENSIONS']


def save_uploaded_file(file, folder=''):
    """
    Lưu file upload
    
    Args:
        file: File object từ request.files
        folder: Thư mục con trong uploads (vd: 'avatars', 'qrcodes')
    
    Returns:
        Tên file đã lưu hoặc None nếu lỗi
    """
    if file and allowed_file(file.filename):
        filename = secure_filename(file.filename)
        
        # Thêm timestamp để tránh trùng tên
        from datetime import datetime
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        name, ext = os.path.splitext(filename)
        filename = f"{name}_{timestamp}{ext}"
        
        # Tạo đường dẫn đầy đủ
        upload_path = os.path.join(current_app.config['UPLOAD_FOLDER'], folder)
        os.makedirs(upload_path, exist_ok=True)
        
        filepath = os.path.join(upload_path, filename)
        file.save(filepath)
        
        return filename
    
    return None


def format_date(date_obj, format='%d/%m/%Y'):
    """
    Format date object thành string
    
    Args:
        date_obj: Date hoặc datetime object
        format: Format string
    
    Returns:
        String đã format
    """
    if date_obj:
        return date_obj.strftime(format)
    return ''


def format_datetime(datetime_obj, format='%d/%m/%Y %H:%M'):
    """
    Format datetime object thành string
    
    Args:
        datetime_obj: Datetime object
        format: Format string
    
    Returns:
        String đã format
    """
    if datetime_obj:
        return datetime_obj.strftime(format)
    return ''


def get_current_hoc_ky():
    """
    Lấy học kỳ hiện tại dựa vào tháng
    
    Returns:
        Tuple (hoc_ky, nam_hoc)
    """
    from datetime import datetime
    now = datetime.now()
    month = now.month
    year = now.year
    
    # HK1: tháng 9-12, HK2: tháng 1-5, Hè: tháng 6-8
    if month >= 9:
        hoc_ky = 'HK1'
        nam_hoc = f"{year}-{year+1}"
    elif month <= 5:
        hoc_ky = 'HK2'
        nam_hoc = f"{year-1}-{year}"
    else:
        hoc_ky = 'Hè'
        nam_hoc = f"{year-1}-{year}"
    
    return hoc_ky, nam_hoc
