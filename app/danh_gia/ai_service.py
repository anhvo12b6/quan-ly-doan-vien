"""
AI Service cho đánh giá đoàn viên
Sử dụng thuật toán rule-based để gợi ý xếp loại
"""
from app.models import DoanVien, ThamGiaHoatDong, HoatDong
from datetime import datetime


class AIEvaluationService:
    """Service xử lý gợi ý đánh giá bằng AI"""
    
    # Tiêu chuẩn xếp loại
    TIEU_CHUAN = {
        'Xuất sắc': {
            'so_hoat_dong_min': 12,
            'diem_tich_cuc_min': 50,
            'ty_le_tham_gia_min': 0.9
        },
        'Tốt': {
            'so_hoat_dong_min': 8,
            'diem_tich_cuc_min': 35,
            'ty_le_tham_gia_min': 0.75
        },
        'Khá': {
            'so_hoat_dong_min': 5,
            'diem_tich_cuc_min': 20,
            'ty_le_tham_gia_min': 0.6
        },
        'Trung bình': {
            'so_hoat_dong_min': 3,
            'diem_tich_cuc_min': 10,
            'ty_le_tham_gia_min': 0.4
        }
    }
    
    @staticmethod
    def tinh_diem_tham_gia(doan_vien_id, hoc_ky, nam_hoc):
        """
        Tính toán số hoạt động và điểm tích cực của đoàn viên
        
        Returns:
            dict: {
                'so_hoat_dong': int,
                'tong_diem': int,
                'ty_le_tham_gia': float,
                'chi_tiet': list
            }
        """
        # Lấy danh sách hoạt động đã tham gia
        tham_gia_list = ThamGiaHoatDong.query.filter_by(
            doan_vien_id=doan_vien_id,
            da_tham_gia=True
        ).all()
        
        # Tính toán
        so_hoat_dong = len(tham_gia_list)
        tong_diem = sum([tg.hoat_dong.diem_tich_cuc for tg in tham_gia_list if tg.hoat_dong])
        
        # Tính tỷ lệ tham gia (so với tổng số hoạt động trong kỳ)
        tong_hoat_dong = HoatDong.query.count()
        ty_le_tham_gia = so_hoat_dong / tong_hoat_dong if tong_hoat_dong > 0 else 0
        
        # Chi tiết các hoạt động
        chi_tiet = []
        for tg in tham_gia_list:
            if tg.hoat_dong:
                chi_tiet.append({
                    'ten': tg.hoat_dong.ten_hoat_dong,
                    'diem': tg.hoat_dong.diem_tich_cuc,
                    'thoi_gian': tg.check_in_time
                })
        
        return {
            'so_hoat_dong': so_hoat_dong,
            'tong_diem': tong_diem,
            'ty_le_tham_gia': ty_le_tham_gia,
            'chi_tiet': chi_tiet
        }
    
    @classmethod
    def goi_y_xep_loai(cls, so_hoat_dong, diem_tich_cuc, ty_le_tham_gia):
        """
        Gợi ý xếp loại dựa trên tiêu chuẩn
        
        Args:
            so_hoat_dong: Số hoạt động đã tham gia
            diem_tich_cuc: Tổng điểm tích cực
            ty_le_tham_gia: Tỷ lệ tham gia (0-1)
            
        Returns:
            str: Xếp loại gợi ý
        """
        # Kiểm tra từ cao xuống thấp
        for xep_loai, tieu_chuan in cls.TIEU_CHUAN.items():
            if (so_hoat_dong >= tieu_chuan['so_hoat_dong_min'] and
                diem_tich_cuc >= tieu_chuan['diem_tich_cuc_min'] and
                ty_le_tham_gia >= tieu_chuan['ty_le_tham_gia_min']):
                return xep_loai
        
        return 'Yếu'
    
    @classmethod
    def danh_gia_doan_vien(cls, doan_vien_id, hoc_ky, nam_hoc):
        """
        Đánh giá toàn diện một đoàn viên
        
        Returns:
            dict: Kết quả đánh giá với gợi ý AI
        """
        # Tính điểm tham gia
        ket_qua = cls.tinh_diem_tham_gia(doan_vien_id, hoc_ky, nam_hoc)
        
        # Gợi ý xếp loại
        xep_loai = cls.goi_y_xep_loai(
            ket_qua['so_hoat_dong'],
            ket_qua['tong_diem'],
            ket_qua['ty_le_tham_gia']
        )
        
        # Tạo nhận xét tự động
        nhan_xet = cls.tao_nhan_xet(
            xep_loai,
            ket_qua['so_hoat_dong'],
            ket_qua['tong_diem']
        )
        
        return {
            'so_hoat_dong': ket_qua['so_hoat_dong'],
            'tong_diem': ket_qua['tong_diem'],
            'ty_le_tham_gia': ket_qua['ty_le_tham_gia'],
            'xep_loai_goi_y': xep_loai,
            'nhan_xet': nhan_xet,
            'chi_tiet': ket_qua['chi_tiet']
        }
    
    @staticmethod
    def tao_nhan_xet(xep_loai, so_hoat_dong, diem_tich_cuc):
        """Tạo nhận xét tự động dựa trên xếp loại"""
        nhan_xet_map = {
            'Xuất sắc': f'Đoàn viên xuất sắc với {so_hoat_dong} hoạt động và {diem_tich_cuc} điểm tích cực. '
                       'Luôn tích cực, nhiệt tình trong mọi hoạt động của chi đoàn. '
                       'Là tấm gương sáng cho các đoàn viên khác noi theo.',
            
            'Tốt': f'Đoàn viên tốt với {so_hoat_dong} hoạt động và {diem_tich_cuc} điểm tích cực. '
                   'Tham gia đầy đủ và tích cực các hoạt động của chi đoàn. '
                   'Cần tiếp tục phát huy để đạt xếp loại cao hơn.',
            
            'Khá': f'Đoàn viên khá với {so_hoat_dong} hoạt động và {diem_tich_cuc} điểm tích cực. '
                   'Tham gia khá tích cực các hoạt động. '
                   'Cần nỗ lực hơn nữa để nâng cao chất lượng tham gia.',
            
            'Trung bình': f'Đoàn viên trung bình với {so_hoat_dong} hoạt động và {diem_tich_cuc} điểm tích cực. '
                         'Tham gia chưa đầy đủ các hoạt động của chi đoàn. '
                         'Cần có ý thức hơn trong việc tham gia sinh hoạt đoàn.',
            
            'Yếu': f'Đoàn viên yếu với {so_hoat_dong} hoạt động và {diem_tich_cuc} điểm tích cực. '
                   'Tham gia rất hạn chế các hoạt động. '
                   'Cần phải nỗ lực nhiều hơn và có ý thức tham gia sinh hoạt đoàn.'
        }
        
        return nhan_xet_map.get(xep_loai, 'Chưa có nhận xét.')
