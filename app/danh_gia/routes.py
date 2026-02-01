"""
Đánh giá Routes
Đánh giá, xếp loại đoàn viên với AI
"""
from flask import render_template, redirect, url_for, flash, request, jsonify
from flask_login import login_required, current_user
from app import db
from app.danh_gia import bp
from app.danh_gia.forms import DanhGiaForm, AutoDanhGiaForm
from app.danh_gia.ai_service import AIEvaluationService
from app.models import DanhGia, DoanVien, ChiDoan
from app.utils import get_current_hoc_ky


@bp.route('/')
@login_required
def index():
    """Danh sách đánh giá"""
    hoc_ky, nam_hoc = get_current_hoc_ky()
    
    # Get filter params
    selected_hoc_ky = request.args.get('hoc_ky', hoc_ky, type=str)
    selected_nam_hoc = request.args.get('nam_hoc', nam_hoc, type=str)
    chi_doan_id = request.args.get('chi_doan', 0, type=int)
    
    # Query
    query = DanhGia.query
    
    if selected_hoc_ky and selected_nam_hoc:
        query = query.filter_by(hoc_ky=selected_hoc_ky, nam_hoc=selected_nam_hoc)
    
    if chi_doan_id:
        query = query.join(DoanVien).filter(DoanVien.chi_doan_id == chi_doan_id)
    
    danh_gia_list = query.order_by(DanhGia.ngay_danh_gia.desc()).all()
    
    # Get chi đoàn list for filter
    chi_doan_list = ChiDoan.query.filter_by(is_active=True).all()
    
    return render_template('danh_gia/index.html',
                         title='Đánh giá - Xếp loại',
                         danh_gia_list=danh_gia_list,
                         chi_doan_list=chi_doan_list,
                         selected_hoc_ky=selected_hoc_ky,
                         selected_nam_hoc=selected_nam_hoc,
                         selected_chi_doan=chi_doan_id)


@bp.route('/create', methods=['GET', 'POST'])
@login_required
def create():
    """Tạo đánh giá mới"""
    form = DanhGiaForm()
    
    # Populate đoàn viên choices
    form.doan_vien_id.choices = [(0, '-- Chọn đoàn viên --')] + [
        (dv.id, f'{dv.ma_doan_vien} - {dv.ho_ten}')
        for dv in DoanVien.query.filter_by(trang_thai='Đang sinh hoạt').order_by(DoanVien.ho_ten).all()
    ]
    
    # Set default values
    hoc_ky, nam_hoc = get_current_hoc_ky()
    if request.method == 'GET':
        form.hoc_ky.data = hoc_ky
        form.nam_hoc.data = nam_hoc
    
    if form.validate_on_submit():
        # Kiểm tra đã có đánh giá chưa
        existing = DanhGia.query.filter_by(
            doan_vien_id=form.doan_vien_id.data,
            hoc_ky=form.hoc_ky.data,
            nam_hoc=form.nam_hoc.data
        ).first()
        
        if existing:
            flash('Đã có đánh giá cho đoàn viên này trong kỳ này!', 'warning')
            return redirect(url_for('danh_gia.edit', id=existing.id))
        
        # Tạo đánh giá mới
        danh_gia = DanhGia()
        danh_gia.doan_vien_id = form.doan_vien_id.data
        danh_gia.hoc_ky = form.hoc_ky.data
        danh_gia.nam_hoc = form.nam_hoc.data
        danh_gia.so_hoat_dong_tham_gia = form.so_hoat_dong_tham_gia.data
        danh_gia.tong_diem_tich_cuc = form.tong_diem_tich_cuc.data
        danh_gia.xep_loai_ai = form.xep_loai_ai.data
        danh_gia.xep_loai_cuoi = form.xep_loai_cuoi.data
        danh_gia.nhan_xet = form.nhan_xet.data
        
        db.session.add(danh_gia)
        db.session.commit()
        
        flash('Đã tạo đánh giá thành công!', 'success')
        return redirect(url_for('danh_gia.index'))
    
    return render_template('danh_gia/create.html',
                         title='Tạo đánh giá mới',
                         form=form)


@bp.route('/<int:id>/edit', methods=['GET', 'POST'])
@login_required
def edit(id):
    """Sửa đánh giá"""
    danh_gia = DanhGia.query.get_or_404(id)
    form = DanhGiaForm(obj=danh_gia)
    
    # Populate đoàn viên choices
    form.doan_vien_id.choices = [
        (danh_gia.doan_vien.id, f'{danh_gia.doan_vien.ma_doan_vien} - {danh_gia.doan_vien.ho_ten}')
    ]
    
    if form.validate_on_submit():
        danh_gia.so_hoat_dong_tham_gia = form.so_hoat_dong_tham_gia.data
        danh_gia.tong_diem_tich_cuc = form.tong_diem_tich_cuc.data
        danh_gia.xep_loai_ai = form.xep_loai_ai.data
        danh_gia.xep_loai_cuoi = form.xep_loai_cuoi.data
        danh_gia.nhan_xet = form.nhan_xet.data
        
        db.session.commit()
        
        flash('Đã cập nhật đánh giá thành công!', 'success')
        return redirect(url_for('danh_gia.index'))
    
    return render_template('danh_gia/edit.html',
                         title='Sửa đánh giá',
                         form=form,
                         danh_gia=danh_gia)


@bp.route('/<int:id>')
@login_required
def detail(id):
    """Chi tiết đánh giá"""
    danh_gia = DanhGia.query.get_or_404(id)
    
    # Lấy chi tiết hoạt động
    ket_qua = AIEvaluationService.tinh_diem_tham_gia(
        danh_gia.doan_vien_id,
        danh_gia.hoc_ky,
        danh_gia.nam_hoc
    )
    
    return render_template('danh_gia/detail.html',
                         title='Chi tiết đánh giá',
                         danh_gia=danh_gia,
                         chi_tiet_hoat_dong=ket_qua['chi_tiet'])


@bp.route('/ai-suggest/<int:doan_vien_id>')
@login_required
def ai_suggest_single(doan_vien_id):
    """API: Gợi ý đánh giá cho một đoàn viên"""
    hoc_ky = request.args.get('hoc_ky', '')
    nam_hoc = request.args.get('nam_hoc', '')
    
    if not hoc_ky or not nam_hoc:
        hoc_ky, nam_hoc = get_current_hoc_ky()
    
    # Gọi AI service
    ket_qua = AIEvaluationService.danh_gia_doan_vien(doan_vien_id, hoc_ky, nam_hoc)
    
    return jsonify({
        'success': True,
        'data': {
            'so_hoat_dong': ket_qua['so_hoat_dong'],
            'tong_diem': ket_qua['tong_diem'],
            'ty_le_tham_gia': round(ket_qua['ty_le_tham_gia'] * 100, 1),
            'xep_loai': ket_qua['xep_loai_goi_y'],
            'nhan_xet': ket_qua['nhan_xet']
        }
    })


@bp.route('/auto-evaluate', methods=['GET', 'POST'])
@login_required
def auto_evaluate():
    """Tự động đánh giá hàng loạt"""
    form = AutoDanhGiaForm()
    
    # Populate chi đoàn choices
    form.chi_doan_id.choices = [(0, 'Tất cả chi đoàn')] + [
        (cd.id, cd.ten_chi_doan)
        for cd in ChiDoan.query.filter_by(is_active=True).order_by(ChiDoan.ten_chi_doan).all()
    ]
    
    # Set default values
    hoc_ky, nam_hoc = get_current_hoc_ky()
    if request.method == 'GET':
        form.hoc_ky.data = hoc_ky
        form.nam_hoc.data = nam_hoc
    
    if form.validate_on_submit():
        # Lấy danh sách đoàn viên
        query = DoanVien.query.filter_by(trang_thai='Đang sinh hoạt')
        
        if form.chi_doan_id.data:
            query = query.filter_by(chi_doan_id=form.chi_doan_id.data)
        
        doan_vien_list = query.all()
        
        # Tự động đánh giá
        created_count = 0
        updated_count = 0
        
        for doan_vien in doan_vien_list:
            # Kiểm tra đã có đánh giá chưa
            existing = DanhGia.query.filter_by(
                doan_vien_id=doan_vien.id,
                hoc_ky=form.hoc_ky.data,
                nam_hoc=form.nam_hoc.data
            ).first()
            
            # Gọi AI đánh giá
            ket_qua = AIEvaluationService.danh_gia_doan_vien(
                doan_vien.id,
                form.hoc_ky.data,
                form.nam_hoc.data
            )
            
            if existing:
                # Cập nhật
                existing.so_hoat_dong_tham_gia = ket_qua['so_hoat_dong']
                existing.tong_diem_tich_cuc = ket_qua['tong_diem']
                existing.xep_loai_ai = ket_qua['xep_loai_goi_y']
                existing.nhan_xet = ket_qua['nhan_xet']
                updated_count += 1
            else:
                # Tạo mới
                danh_gia = DanhGia()
                danh_gia.doan_vien_id = doan_vien.id
                danh_gia.hoc_ky = form.hoc_ky.data
                danh_gia.nam_hoc = form.nam_hoc.data
                danh_gia.so_hoat_dong_tham_gia = ket_qua['so_hoat_dong']
                danh_gia.tong_diem_tich_cuc = ket_qua['tong_diem']
                danh_gia.xep_loai_ai = ket_qua['xep_loai_goi_y']
                danh_gia.xep_loai_cuoi = ket_qua['xep_loai_goi_y']  # Mặc định = AI
                danh_gia.nhan_xet = ket_qua['nhan_xet']
                
                db.session.add(danh_gia)
                created_count += 1
        
        db.session.commit()
        
        flash(f'Đã tự động đánh giá: {created_count} mới, {updated_count} cập nhật!', 'success')
        return redirect(url_for('danh_gia.index'))
    
    return render_template('danh_gia/auto_evaluate.html',
                         title='Tự động đánh giá',
                         form=form)


@bp.route('/ai-suggest')
@login_required
def ai_suggest():
    """Trang gợi ý AI"""
    return redirect(url_for('danh_gia.auto_evaluate'))
