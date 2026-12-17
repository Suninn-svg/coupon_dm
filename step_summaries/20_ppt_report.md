# Bước 20 — Sinh bài trình chiếu PowerPoint Báo cáo Đồ án (`14_generate_ppt_report.py`)

## 1. Đã thêm / cập nhật
- Sao chép template Slidesgo vào `templates/Minimalist_Korean_Aesthetic_Pitch_Deck.pptx`.
- Viết script [14_generate_ppt_report.py](../14_generate_ppt_report.py) tạo bài trình chiếu **16 slides** (tỷ lệ 16:9, `10.0" × 5.62"`) xuất ra [docs/Bao_Cao_Do_An_Khai_Thac_Du_Lieu.pptx](../docs/Bao_Cao_Do_An_Khai_Thac_Du_Lieu.pptx) (`6.34 MB`).
- Ghim `python-pptx==1.0.2` vào [requirements.txt](../requirements.txt).

## 2. Thiết kế & kiểm định
- **Giữ nguyên template gốc**: Kế thừa Master 0 (`simple-light-2`), các layout gốc (`TITLE`, `CUSTOM_17`, `TITLE_ONLY`), họa tiết hữu cơ bo góc và bảng màu Minimalist Korean Aesthetic (`#1E1E1E`, `#664B34`, `#887C62`, `#D4CBBB`, `#E7E2D6`, `#E2B0A6`, `#FFFFFF`), xóa sạch 91 slide mẫu thừa (giữ tệp nhẹ `6.34 MB`, 0 slide XML rác).
- **Font tiếng Việt chuẩn**: Sử dụng `Segoe UI` đồng bộ toàn bộ text run để không vỡ dấu tiếng Việt.
- **Số liệu động & biểu đồ 300 DPI**: Toàn bộ số liệu đọc trực tiếp từ `outputs/tables/*.csv` và `outputs/models/*.json`; nhúng **16 biểu đồ 300 DPI** từ `outputs/figures/` giữ nguyên tỷ lệ khung hình (không bóp méo).
- **Kiểm tra trực quan (Microsoft PowerPoint PNG export)**: Đã xuất toàn bộ 16 slide thành ảnh `1280×720` và duyệt mắt từng slide — sửa lỗi xuống dòng tiêu đề ở Slide 6/8/13/14, căn chỉnh lại placeholder Slide 2, sửa khóa kịch bản `S1_Baseline_Preprocessed` (`0.7733`) ở Slide 10 và kiểm tra **0 shape tràn khung**.
