# Bước 21 — Tách script Word/PPT khỏi flow & Chuẩn hóa Báo cáo Word theo mẫu HUIT (`BaiTapNhomKDL`)

## 1. Tách script báo cáo ra khỏi pipeline kỹ thuật
- Loại bỏ `05_generate_word_report.py`, `14_generate_ppt_report.py` và thư mục `templates/` khỏi mã nguồn dự án `DM_Project` (chuyển sang công cụ biên soạn bên ngoài; tệp báo cáo thành phẩm `.docx` và `.pptx` được đặt trực tiếp trong thư mục `docs/`).
- Cập nhật [run_all.py](../run_all.py): điều phối trọn gọn **14 bước kỹ thuật cốt lõi** (`00 → 01 → 02 → 03 → 04 → 06 → 07 → 08 → 09 → 10 → smoke_test → 11 → 12 → test_warehouse`).
- Cập nhật [README.md](../README.md) (mô tả 7 trang Streamlit, `test_erd.py`, và luồng 14 bước) và [requirements.txt](../requirements.txt) (gỡ `python-docx`, `python-pptx` khỏi dependencies runtime của dự án).

## 2. Chuẩn hóa & cập nhật `docs/Bao_Cao_Do_An_Khai_Thac_Du_Lieu.docx`
- **Định dạng theo mẫu `BaiTapNhomKDL` (HUIT — Trường ĐH Công Thương TP.HCM)**:
  - **Trang bìa** (Section 1, không đánh số trang): tiêu ngữ Bộ Công Thương / Trường ĐH Công Thương TP.HCM / Khoa CNTT, khung chờ chèn logo HUIT, tên đề tài, khối thông tin GVHD & nhóm sinh viên lệch phải, địa điểm/thời gian cuối trang.
  - **Phần tiền mục** (Section 2, đánh số La Mã thường `i, ii, iii, iv` góc dưới phải): `LỜI CAM ĐOAN`, `LỜI CÁM ƠN` (môn Khai thác dữ liệu), `MỤC LỤC` tự động (`TOC \o "1-3" \h \z \u`) đã cập nhật số trang thật bằng Microsoft Word.
  - **Phần `NỘI DUNG`** (Section 3, đánh số Ả Rập bắt đầu lại từ `1` góc dưới phải): Times New Roman 13pt, giãn dòng 1.5, căn đều, đề mục thập phân màu đen đậm (`1`, `1.1`, `1.2`, ..., `8`), chú thích `Hình X.Y:` / `Bảng X.Y:`.
- **Bổ sung đầy đủ các cập nhật mới nhất**:
  - **Mục 4 (mới mở rộng chi tiết)**: Kiến trúc Data Warehouse 3 tầng (Staging → Core → Star Schema), **hình sơ đồ Star Schema 300 DPI (`Hình 4.1`)**, chi tiết từng bảng Fact & Dimension kèm **6 khóa ngoại thật**, `warehouse/erd.py` & `warehouse/db.py` (`read_only=True` dùng chung), kết quả kiểm thử `test_warehouse.py` & `test_erd.py` (6/6 đạt).
  - **Mục 7.6 (cập nhật mới)**: Chuyển hoàn toàn từ FastAPI sang ứng dụng **Streamlit 7 trang** (`dashboard/app.py`), khắc phục lỗi hiển thị Dark Theme (`.streamlit/config.toml`), chi tiết Trang 6 (Nhập tay 22 thông số & Tải CSV hàng loạt tính độ đo trực tiếp) và Trang 7 (Sơ đồ Data Warehouse tự sinh), sẵn sàng triển khai Streamlit Cloud.
  - **Mục 1.2 & Mục 8.2**: Cập nhật kiến trúc pipeline 14 bước không còn script báo cáo và nhật ký đầy đủ đến giai đoạn hoàn thiện.
