"""
OCR Service cho nhận diện thông tin từ CCCD/Thẻ sinh viên
Sử dụng Tesseract OCR
"""
import re
from datetime import datetime
import os


class OCRService:
    """Service xử lý OCR cho CCCD và thẻ sinh viên"""
    
    @staticmethod
    def extract_cccd_info(image_path):
        """
        Trích xuất thông tin từ CCCD
        
        Args:
            image_path: Đường dẫn đến ảnh CCCD
            
        Returns:
            dict: Thông tin trích xuất được
        """
        try:
            # Import pytesseract (cần cài đặt)
            try:
                import pytesseract
                from PIL import Image
                
                # Cấu hình đường dẫn Tesseract cho Windows
                pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
                
            except ImportError:
                return {
                    'success': False,
                    'error': 'Chưa cài đặt pytesseract. Vui lòng cài: pip install pytesseract pillow',
                    'data': {}
                }
            
            # Đọc ảnh
            image = Image.open(image_path)
            
            # OCR với tiếng Việt
            text = pytesseract.image_to_string(image, lang='vie')
            
            # Parse thông tin
            info = OCRService._parse_cccd_text(text)
            
            return {
                'success': True,
                'data': info,
                'raw_text': text
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'data': {}
            }
    
    @staticmethod
    def _parse_cccd_text(text):
        """Parse text từ CCCD với thuật toán cải tiến"""
        info = {
            'ho_ten': '',
            'ngay_sinh': None,
            'gioi_tinh': '',
            'so_cccd': '',
            'dia_chi': ''
        }
        
        # Chuẩn hóa text
        text = text.replace('\r\n', '\n').replace('\r', '\n')
        lines = [line.strip() for line in text.split('\n') if line.strip()]
        
        # Join tất cả text để tìm kiếm dễ hơn
        full_text = ' '.join(lines)
        
        # Tìm số CCCD (12 chữ số) - ưu tiên cao nhất
        cccd_patterns = [
            r'(?:No\.|ID|Số|Number)[:\s]*(\d{12})',  # Có label
            r'\b(\d{12})\b',  # Standalone 12 digits
        ]
        for pattern in cccd_patterns:
            match = re.search(pattern, full_text)
            if match:
                info['so_cccd'] = match.group(1)
                break
        
        # Tìm ngày sinh với nhiều format
        date_patterns = [
            r'(?:Date of birth|Ngày sinh|DOB)[:\s]*(\d{2})[/-](\d{2})[/-](\d{4})',
            r'(\d{2})[/-](\d{2})[/-](\d{4})',  # DD/MM/YYYY hoặc DD-MM-YYYY
        ]
        for pattern in date_patterns:
            match = re.search(pattern, full_text)
            if match:
                try:
                    day, month, year = match.groups()
                    # Validate date
                    if 1 <= int(day) <= 31 and 1 <= int(month) <= 12 and 1900 <= int(year) <= 2010:
                        info['ngay_sinh'] = f"{year}-{month}-{day}"
                        break
                except:
                    pass
        
        # Tìm giới tính
        gender_patterns = [
            (r'\b(?:Sex|Giới tính)[:\s]*(Nam|Male|M)\b', 'Nam'),
            (r'\b(?:Sex|Giới tính)[:\s]*(Nữ|Female|F)\b', 'Nữ'),
            (r'\bNam\b', 'Nam'),
            (r'\bNữ\b', 'Nữ'),
        ]
        for pattern, gender in gender_patterns:
            if re.search(pattern, full_text, re.IGNORECASE):
                info['gioi_tinh'] = gender
                break
        
        # Tìm họ tên - phức tạp hơn
        name_found = False
        for i, line in enumerate(lines):
            line_lower = line.lower()
            
            # Nếu dòng chứa "họ và tên" hoặc "full name"
            if any(keyword in line_lower for keyword in ['họ và tên', 'họ tên', 'full name', 'name']):
                # Kiểm tra xem tên có ngay sau dấu : không
                if ':' in line:
                    parts = line.split(':', 1)
                    if len(parts) > 1 and parts[1].strip():
                        candidate = parts[1].strip()
                        if len(candidate) > 3 and not candidate.isdigit():
                            info['ho_ten'] = candidate.upper()
                            name_found = True
                            break
                
                # Nếu không, lấy dòng tiếp theo
                if i + 1 < len(lines):
                    candidate = lines[i + 1].strip()
                    # Validate: phải là chữ, không phải số, độ dài hợp lý
                    if len(candidate) > 3 and not candidate.isdigit() and not re.match(r'^\d', candidate):
                        info['ho_ten'] = candidate.upper()
                        name_found = True
                        break
        
        # Nếu chưa tìm được tên, thử tìm dòng toàn chữ in hoa đầu tiên (thường là tên)
        if not name_found:
            for line in lines[:5]:  # Chỉ tìm trong 5 dòng đầu
                if len(line) > 5 and line.isupper() and not any(char.isdigit() for char in line):
                    # Bỏ qua các từ khóa
                    if not any(kw in line for kw in ['SOCIALIST', 'REPUBLIC', 'VIỆT NAM', 'CARD', 'CITIZEN']):
                        info['ho_ten'] = line
                        break
        
        # Tìm địa chỉ
        address_found = False
        for i, line in enumerate(lines):
            line_lower = line.lower()
            
            # Tìm keyword địa chỉ
            if any(keyword in line_lower for keyword in ['nơi thường trú', 'place of residence', 'address', 'địa chỉ']):
                # Lấy 2-3 dòng tiếp theo làm địa chỉ
                address_parts = []
                for j in range(i + 1, min(i + 4, len(lines))):
                    candidate = lines[j].strip()
                    # Bỏ qua dòng chứa số CCCD hoặc ngày sinh
                    if len(candidate) > 5 and not re.match(r'^\d{12}$', candidate):
                        if not re.match(r'^\d{2}[/-]\d{2}[/-]\d{4}$', candidate):
                            address_parts.append(candidate)
                
                if address_parts:
                    info['dia_chi'] = ', '.join(address_parts)
                    address_found = True
                    break
        
        return info
    
    @staticmethod
    def extract_student_card_info(image_path):
        """
        Trích xuất thông tin từ thẻ sinh viên
        
        Args:
            image_path: Đường dẫn đến ảnh thẻ SV
            
        Returns:
            dict: Thông tin trích xuất được
        """
        try:
            try:
                import pytesseract
                from PIL import Image
                
                # Cấu hình đường dẫn Tesseract cho Windows
                pytesseract.pytesseract.tesseract_cmd = r'C:\Program Files\Tesseract-OCR\tesseract.exe'
                
            except ImportError:
                return {
                    'success': False,
                    'error': 'Chưa cài đặt pytesseract',
                    'data': {}
                }
            
            # Đọc ảnh
            image = Image.open(image_path)
            
            # OCR với tiếng Việt
            text = pytesseract.image_to_string(image, lang='vie')
            
            # Parse thông tin
            info = OCRService._parse_student_card_text(text)
            
            return {
                'success': True,
                'data': info,
                'raw_text': text
            }
            
        except Exception as e:
            return {
                'success': False,
                'error': str(e),
                'data': {}
            }
    
    @staticmethod
    def _parse_student_card_text(text):
        """Parse text từ thẻ sinh viên"""
        info = {
            'ma_sinh_vien': '',
            'ho_ten': '',
            'ngay_sinh': None,
            'lop': '',
            'khoa': ''
        }
        
        lines = text.split('\n')
        
        for i, line in enumerate(lines):
            line_clean = line.strip()
            
            # Tìm mã sinh viên (thường bắt đầu bằng chữ + số)
            msv_match = re.search(r'\b([A-Z]{2,4}\d{6,10})\b', line_clean)
            if msv_match:
                info['ma_sinh_vien'] = msv_match.group(1)
            
            # Tìm họ tên
            if 'họ và tên' in line_clean.lower() or 'họ tên' in line_clean.lower():
                if i + 1 < len(lines):
                    info['ho_ten'] = lines[i + 1].strip()
            
            # Tìm ngày sinh
            date_match = re.search(r'(\d{2})[/-](\d{2})[/-](\d{4})', line_clean)
            if date_match and not info['ngay_sinh']:
                try:
                    day, month, year = date_match.groups()
                    info['ngay_sinh'] = f"{year}-{month}-{day}"
                except:
                    pass
            
            # Tìm lớp
            if 'lớp' in line_clean.lower():
                lop_match = re.search(r'lớp[:\s]*([A-Z0-9]+)', line_clean, re.IGNORECASE)
                if lop_match:
                    info['lop'] = lop_match.group(1)
            
            # Tìm khoa
            if 'khoa' in line_clean.lower() and 'học' not in line_clean.lower():
                khoa_match = re.search(r'khoa[:\s]*(.+)', line_clean, re.IGNORECASE)
                if khoa_match:
                    info['khoa'] = khoa_match.group(1).strip()
        
        return info
    
    @staticmethod
    def simulate_ocr_demo(card_type='cccd'):
        """
        Tạo dữ liệu demo cho OCR (khi chưa có ảnh thật)
        
        Args:
            card_type: 'cccd' hoặc 'student_card'
            
        Returns:
            dict: Dữ liệu demo
        """
        if card_type == 'cccd':
            return {
                'success': True,
                'data': {
                    'ho_ten': 'NGUYỄN VĂN AN',
                    'ngay_sinh': '2003-05-15',
                    'gioi_tinh': 'Nam',
                    'so_cccd': '079203012345',
                    'dia_chi': 'Số 123, Đường Lê Lợi, Phường 1, TP. Quảng Ngãi, Quảng Ngãi'
                },
                'raw_text': 'Demo OCR - CCCD',
                'is_demo': True
            }
        else:  # student_card
            return {
                'success': True,
                'data': {
                    'ma_sinh_vien': 'DV2024001',
                    'ho_ten': 'NGUYỄN VĂN AN',
                    'ngay_sinh': '2003-05-15',
                    'lop': 'CNTT2021',
                    'khoa': 'Công nghệ Thông tin'
                },
                'raw_text': 'Demo OCR - Thẻ sinh viên',
                'is_demo': True
            }
