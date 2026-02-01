"""
Đoàn viên Routes
CRUD operations cho Đoàn viên
"""
from flask import render_template, redirect, url_for, flash, request
from flask_login import login_required, current_user
from app import db
from app.doan_vien import bp
from app.models import DoanVien, ChiDoan, ThamGiaHoatDong


@bp.route('/')
@login_required
def index():
    """Danh sách đoàn viên"""
    page = request.args.get('page', 1, type=int)
    search = request.args.get('search', '', type=str)
    chi_doan_id = request.args.get('chi_doan', 0, type=int)
    
    # Base query
    query = DoanVien.query
    
    # Filter by search
    if search:
        query = query.filter(
            (DoanVien.ho_ten.contains(search)) |
            (DoanVien.ma_doan_vien.contains(search))
        )
    
    # Filter by chi đoàn
    if chi_doan_id:
        query = query.filter_by(chi_doan_id=chi_doan_id)
    
    # Paginate
    doan_vien_list = query.order_by(DoanVien.ho_ten).paginate(
        page=page, per_page=20, error_out=False
    )
    
    # Get all chi đoàn for filter
    chi_doan_list = ChiDoan.query.filter_by(is_active=True).order_by(
        ChiDoan.ten_chi_doan
    ).all()
    
    return render_template('doan_vien/index.html',
                         title='Quản lý Đoàn viên',
                         doan_vien_list=doan_vien_list,
                         chi_doan_list=chi_doan_list,
                         search=search,
                         selected_chi_doan=chi_doan_id)


@bp.route('/<int:id>')
@login_required
def detail(id):
    """Chi tiết đoàn viên"""
    doan_vien = DoanVien.query.get_or_404(id)
    
    # Lấy lịch sử tham gia hoạt động
    hoat_dong_list = doan_vien.tham_gia.filter_by(
        da_tham_gia=True
    ).order_by('check_in_time desc').limit(10).all()
    
    return render_template('doan_vien/detail.html',
                         title=doan_vien.ho_ten,
                         doan_vien=doan_vien,
                         hoat_dong_list=hoat_dong_list)


@bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """Tạo đoàn viên mới"""
    if request.method == 'POST':
        # TODO: Xử lý lưu đoàn viên
        flash('Chức năng lưu đang phát triển!', 'info')
        return redirect(url_for('doan_vien.index'))
    
    # GET: Hiển thị form
    chi_doan_list = ChiDoan.query.filter_by(is_active=True).order_by(ChiDoan.ten_chi_doan).all()
    return render_template('doan_vien/create.html',
                         title='Thêm đoàn viên mới',
                         chi_doan_list=chi_doan_list)


@bp.route('/<int:id>/edit')
@login_required
def edit(id):
    """Sửa đoàn viên"""
    flash('Chức năng đang phát triển!', 'info')
    return redirect(url_for('doan_vien.index'))


@bp.route('/import-excel')
@login_required
def import_excel():
    """Import đoàn viên từ Excel"""
    flash('Chức năng đang phát triển!', 'info')
    return redirect(url_for('doan_vien.index'))


@bp.route('/ocr-scan', methods=['POST'])
@login_required
def ocr_scan():
    """API: Quét OCR từ ảnh CCCD/Thẻ SV"""
    from flask import jsonify
    from app.doan_vien.ocr_service import OCRService
    from werkzeug.utils import secure_filename
    import os
    
    if 'image' not in request.files:
        return jsonify({
            'success': False,
            'error': 'Không có file ảnh'
        }), 400
    
    file = request.files['image']
    card_type = request.form.get('card_type', 'cccd')  # cccd hoặc student_card
    
    if file.filename == '':
        return jsonify({
            'success': False,
            'error': 'Chưa chọn file'
        }), 400
    
    # Kiểm tra định dạng file
    allowed_extensions = {'png', 'jpg', 'jpeg', 'gif'}
    if '.' not in file.filename or \
       file.filename.rsplit('.', 1)[1].lower() not in allowed_extensions:
        return jsonify({
            'success': False,
            'error': 'Định dạng file không hợp lệ. Chỉ chấp nhận: png, jpg, jpeg, gif'
        }), 400
    
    try:
        # Lưu file tạm
        filename = secure_filename(file.filename)
        temp_path = os.path.join('temp', filename)
        os.makedirs('temp', exist_ok=True)
        file.save(temp_path)
        
        # Xử lý OCR
        if card_type == 'cccd':
            result = OCRService.extract_cccd_info(temp_path)
        else:
            result = OCRService.extract_student_card_info(temp_path)
        
        # Xóa file tạm
        if os.path.exists(temp_path):
            os.remove(temp_path)
        
        return jsonify(result)
        
    except Exception as e:
        return jsonify({
            'success': False,
            'error': str(e)
        }), 500


@bp.route('/ocr-demo')
@login_required
def ocr_demo():
    """API: Demo OCR (không cần ảnh thật)"""
    from flask import jsonify
    from app.doan_vien.ocr_service import OCRService
    
    card_type = request.args.get('type', 'cccd')
    result = OCRService.simulate_ocr_demo(card_type)
    
    return jsonify(result)
