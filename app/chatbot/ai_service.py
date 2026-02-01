"""
Chatbot AI Service
Hệ thống chatbot tra cứu quy định Đoàn với NLP đơn giản
"""
import re
from difflib import get_close_matches


class ChatbotAI:
    """AI Service cho chatbot tra cứu quy định Đoàn"""
    
    # Cơ sở tri thức về quy định Đoàn
    KNOWLEDGE_BASE = {
        # Điều kiện kết nạp
        'dieu_kien_ket_nap': {
            'keywords': ['điều kiện', 'kết nạp', 'gia nhập', 'vào đoàn', 'trở thành đoàn viên'],
            'answer': """
**Điều kiện kết nạp đoàn viên:**

1. **Độ tuổi:** Từ 16 đến 30 tuổi
2. **Phẩm chất:** 
   - Có lý tưởng cách mạng
   - Yêu Tổ quốc, yêu Chủ nghĩa xã hội
   - Có ý thức tổ chức kỷ luật
3. **Thủ tục:**
   - Viết đơn xin vào Đoàn
   - Có 2 đoàn viên giới thiệu
   - Được chi đoàn thông qua
   - Được cấp trên phê duyệt

**Lưu ý:** Sinh viên đại học thường được kết nạp khi nhập học.
            """
        },
        
        # Quyền của đoàn viên
        'quyen_doan_vien': {
            'keywords': ['quyền', 'được quyền', 'quyền lợi', 'đoàn viên được'],
            'answer': """
**Quyền của đoàn viên:**

1. **Tham gia sinh hoạt** chi đoàn, đoàn cơ sở
2. **Được bầu cử và ứng cử** vào các cấp lãnh đạo Đoàn
3. **Được đào tạo, bồi dưỡng** về chính trị, nghiệp vụ
4. **Được bảo vệ** khi bị vu khống, đối xử bất công
5. **Được tham gia** các hoạt động văn hóa, thể thao, từ thiện
6. **Được hưởng** các chế độ, chính sách của Đoàn
7. **Được phản ánh** ý kiến, kiến nghị với tổ chức Đoàn
            """
        },
        
        # Nghĩa vụ của đoàn viên
        'nghia_vu_doan_vien': {
            'keywords': ['nghĩa vụ', 'trách nhiệm', 'phải làm', 'bổn phận'],
            'answer': """
**Nghĩa vụ của đoàn viên:**

1. **Chấp hành** Điều lệ Đoàn, nghị quyết của tổ chức Đoàn
2. **Tham gia** đầy đủ sinh hoạt chi đoàn
3. **Học tập** nâng cao trình độ chính trị, văn hóa, chuyên môn
4. **Tham gia** các phong trào, hoạt động do Đoàn tổ chức
5. **Nộp đoàn phí** đầy đủ, đúng hạn
6. **Giữ gìn** đạo đức, lối sống lành mạnh
7. **Tuyên truyền** đường lối, chính sách của Đảng và Nhà nước
8. **Đoàn kết** giúp đỡ đoàn viên, thanh niên
            """
        },
        
        # Tiêu chuẩn xếp loại
        'tieu_chuan_xep_loai': {
            'keywords': ['tiêu chuẩn', 'xếp loại', 'đánh giá', 'xuất sắc', 'tốt', 'khá'],
            'answer': """
**Tiêu chuẩn xếp loại đoàn viên:**

**Xuất sắc:**
- Tham gia ≥ 12 hoạt động/học kỳ
- Điểm tích cực ≥ 50
- Tỷ lệ tham gia ≥ 90%
- Hoàn thành xuất sắc nhiệm vụ

**Tốt:**
- Tham gia ≥ 8 hoạt động/học kỳ
- Điểm tích cực ≥ 35
- Tỷ lệ tham gia ≥ 75%
- Hoàn thành tốt nhiệm vụ

**Khá:**
- Tham gia ≥ 5 hoạt động/học kỳ
- Điểm tích cực ≥ 20
- Tỷ lệ tham gia ≥ 60%

**Trung bình:**
- Tham gia ≥ 3 hoạt động/học kỳ
- Điểm tích cực ≥ 10
            """
        },
        
        # Đoàn phí
        'doan_phi': {
            'keywords': ['đoàn phí', 'nộp phí', 'tiền đoàn', 'phí'],
            'answer': """
**Quy định về đoàn phí:**

1. **Mức đóng:** 1% thu nhập hoặc theo quy định của từng đơn vị
2. **Thời gian:** Nộp hàng tháng hoặc theo học kỳ
3. **Cách nộp:** Qua chi đoàn hoặc chuyển khoản
4. **Miễn giảm:** Trường hợp khó khăn có thể xin miễn giảm

**Lưu ý:** Sinh viên thường nộp theo học kỳ, khoảng 20.000-50.000đ/học kỳ tùy trường.
            """
        },
        
        # Chuyển sinh hoạt đoàn
        'chuyen_sinh_hoat': {
            'keywords': ['chuyển đoàn', 'chuyển sinh hoạt', 'chuyển trường', 'giới thiệu đoàn'],
            'answer': """
**Thủ tục chuyển sinh hoạt đoàn:**

1. **Khi chuyển đi:**
   - Làm đơn xin chuyển sinh hoạt
   - Nhận giấy giới thiệu đoàn
   - Hoàn thành nghĩa vụ tại chi đoàn cũ

2. **Khi đến nơi mới:**
   - Nộp giấy giới thiệu trong vòng 30 ngày
   - Đăng ký sinh hoạt với chi đoàn mới
   - Tham gia sinh hoạt đầy đủ

**Lưu ý:** Quá 6 tháng không chuyển sinh hoạt có thể bị xóa tên.
            """
        },
        
        # Khen thưởng
        'khen_thuong': {
            'keywords': ['khen thưởng', 'giấy khen', 'bằng khen', 'phần thưởng'],
            'answer': """
**Các hình thức khen thưởng:**

1. **Giấy khen** của chi đoàn, đoàn cơ sở
2. **Bằng khen** của Đoàn Trường, Thành Đoàn
3. **Huân chương, huy chương** (cấp cao)
4. **Danh hiệu:**
   - Đoàn viên xuất sắc
   - Chiến sĩ tình nguyện tiêu biểu
   - Gương mặt trẻ tiêu biểu

**Điều kiện:** Hoàn thành xuất sắc nhiệm vụ, có thành tích nổi bật.
            """
        },
        
        # Kỷ luật
        'ky_luat': {
            'keywords': ['kỷ luật', 'vi phạm', 'xử lý', 'phạt'],
            'answer': """
**Các hình thức kỷ luật:**

1. **Nhắc nhở** (miệng hoặc văn bản)
2. **Cảnh cáo**
3. **Khiển trách**
4. **Cách chức** trong Đoàn
5. **Khai trừ** khỏi Đoàn

**Vi phạm thường gặp:**
- Không tham gia sinh hoạt đầy đủ
- Không nộp đoàn phí
- Vi phạm kỷ luật nhà trường
- Có hành vi không phù hợp với đoàn viên

**Lưu ý:** Mọi hình thức kỷ luật phải được xem xét kỹ lưỡng và công khai.
            """
        },
        
        # Ra đoàn
        'ra_doan': {
            'keywords': ['ra đoàn', 'hết tuổi', 'thôi đoàn', 'nghỉ đoàn'],
            'answer': """
**Quy định về ra đoàn:**

1. **Ra đoàn theo tuổi:** Khi đủ 30 tuổi
2. **Ra đoàn trước tuổi:**
   - Xin ra đoàn tự nguyện
   - Bị khai trừ
   - Chuyển sang Đảng

**Thủ tục:**
- Làm đơn xin ra đoàn (nếu tự nguyện)
- Chi đoàn họp xem xét
- Được cấp giấy chứng nhận đoàn viên

**Lưu ý:** Đoàn viên ưu tú có thể được giới thiệu vào Đảng trước khi ra đoàn.
            """
        }
    }
    
    @classmethod
    def normalize_text(cls, text):
        """Chuẩn hóa văn bản"""
        # Chuyển về chữ thường
        text = text.lower()
        # Xóa dấu câu thừa
        text = re.sub(r'[^\w\s]', ' ', text)
        # Xóa khoảng trắng thừa
        text = ' '.join(text.split())
        return text
    
    @classmethod
    def find_best_match(cls, question):
        """Tìm câu trả lời phù hợp nhất"""
        question_normalized = cls.normalize_text(question)
        
        best_match = None
        max_score = 0
        
        for topic, data in cls.KNOWLEDGE_BASE.items():
            score = 0
            
            # Kiểm tra keywords
            for keyword in data['keywords']:
                if keyword in question_normalized:
                    score += 2
            
            # Kiểm tra từ khóa gần đúng
            words = question_normalized.split()
            for keyword in data['keywords']:
                matches = get_close_matches(keyword, words, n=1, cutoff=0.8)
                if matches:
                    score += 1
            
            if score > max_score:
                max_score = score
                best_match = data['answer']
        
        return best_match, max_score
    
    @classmethod
    def get_answer(cls, question):
        """
        Trả lời câu hỏi
        
        Args:
            question: Câu hỏi của người dùng
            
        Returns:
            dict: {
                'answer': str,
                'confidence': float (0-1),
                'suggestions': list
            }
        """
        if not question or len(question.strip()) < 3:
            return {
                'answer': 'Xin lỗi, câu hỏi quá ngắn. Bạn có thể hỏi rõ hơn được không?',
                'confidence': 0,
                'suggestions': cls.get_suggestions()
            }
        
        answer, score = cls.find_best_match(question)
        
        if answer and score >= 2:
            confidence = min(score / 5, 1.0)  # Normalize to 0-1
            return {
                'answer': answer.strip(),
                'confidence': confidence,
                'suggestions': []
            }
        else:
            return {
                'answer': """
Xin lỗi, tôi chưa hiểu câu hỏi của bạn. 

Bạn có thể hỏi về:
- Điều kiện kết nạp đoàn
- Quyền và nghĩa vụ của đoàn viên
- Tiêu chuẩn xếp loại
- Đoàn phí
- Chuyển sinh hoạt đoàn
- Khen thưởng và kỷ luật
- Ra đoàn

Hoặc thử đặt câu hỏi khác!
                """.strip(),
                'confidence': 0,
                'suggestions': cls.get_suggestions()
            }
    
    @classmethod
    def get_suggestions(cls):
        """Lấy danh sách câu hỏi gợi ý"""
        return [
            'Điều kiện kết nạp đoàn viên là gì?',
            'Quyền của đoàn viên là gì?',
            'Nghĩa vụ của đoàn viên là gì?',
            'Tiêu chuẩn xếp loại đoàn viên xuất sắc?',
            'Đoàn phí là bao nhiêu?',
            'Thủ tục chuyển sinh hoạt đoàn như thế nào?',
            'Khi nào thì ra đoàn?'
        ]
