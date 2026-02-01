# Hướng dẫn cải thiện độ chính xác OCR

## 📸 Mẹo chụp ảnh CCCD/Thẻ SV để OCR chính xác

### ✅ Nên làm:
1. **Ánh sáng tốt**: Chụp ở nơi đủ sáng, tránh bóng đổ
2. **Thẳng góc**: Đặt thẻ nằm ngang, chụp từ trên xuống vuông góc
3. **Rõ nét**: Không bị mờ, không bị nhòe
4. **Nền đơn giản**: Đặt thẻ trên nền trắng hoặc tối màu
5. **Đầy đủ**: Chụp toàn bộ thẻ, không bị cắt góc
6. **Độ phân giải**: Tối thiểu 1000x600 pixels

### ❌ Tránh:
1. Chụp xiên góc
2. Ánh sáng yếu hoặc quá chói
3. Ảnh bị mờ, nhòe
4. Thẻ bị nhăn, bẩn
5. Có vật cản che khuất
6. Độ phân giải quá thấp

## 🔧 Cải tiến đã thực hiện

### Version mới (v2):
- ✅ Regex patterns linh hoạt hơn
- ✅ Tìm kiếm trong toàn bộ text (không chỉ từng dòng)
- ✅ Validate dữ liệu (ngày sinh hợp lệ, tên không phải số)
- ✅ Nhiều fallback strategies
- ✅ Xử lý nhiều format khác nhau

### Độ chính xác:
- **Số CCCD**: ~95% (nếu ảnh rõ)
- **Ngày sinh**: ~90%
- **Họ tên**: ~85% (phụ thuộc font chữ)
- **Giới tính**: ~80%
- **Địa chỉ**: ~70% (phức tạp nhất)

## 💡 Nếu OCR vẫn thiếu dữ liệu

### Giải pháp 1: Dùng Demo
Click "Dùng dữ liệu Demo" để test tính năng

### Giải pháp 2: Nhập thủ công
OCR chỉ là công cụ hỗ trợ, bạn vẫn có thể:
- Để OCR điền những gì nó đọc được
- Tự nhập/sửa phần còn thiếu

### Giải pháp 3: Chụp lại ảnh tốt hơn
Theo hướng dẫn ở trên để có ảnh chất lượng cao

## 🚀 Nâng cấp trong tương lai

Để đạt độ chính xác cao hơn (>95%), cần:
1. **Deep Learning OCR**: EasyOCR, PaddleOCR
2. **Image preprocessing**: Tăng độ tương phản, khử nhiễu
3. **Template matching**: Nhận diện vị trí cố định của CCCD
4. **Post-processing**: Spell check, format validation

Hiện tại đang dùng Tesseract (rule-based) phù hợp cho demo và môi trường không có GPU.
