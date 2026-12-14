# Tóm tắt Bước D: Dọn dẹp Dự án & Hoàn thiện Pipeline Điều phối (`run_all.py`)

## 1. Đã thay đổi / bổ sung gì?
- Tạo file [.gitignore](file:///d:/Working/KTDL/DM_Project/.gitignore) loại trừ `.venv/`, `venv/`, `__pycache__/`, `*.py[cod]`, tệp tạm IDE/Office (`~$*.docx`, `~$*.xlsx`) và `catboost_info/` để tránh đưa file rác vào kho mã nguồn hoặc gói nén nộp bài.
- Cập nhật [run_all.py](file:///d:/Working/KTDL/DM_Project/run_all.py) điều phối tuần tự toàn bộ **11 bước** từ EDA, Khai thác luật & Phân cụm, Tiền xử lý, So sánh 10 mô hình, Group Split (A1), Overfit Gap (A3), Cross-Validation 5-Fold (A2), Hyperparameter Tuning & Threshold (B1–B2), Đóng gói mô hình cuối (C2–C3), Smoke Test đến Sinh báo cáo Word (E).
- Khi bất kỳ bước nào trả mã lỗi `!= 0`, `run_all.py` lập tức dừng lại và in thông báo lỗi rõ ràng ra `stderr` kèm số thứ tự bước, tên script và mã lỗi.

## 2. Kết quả kiểm tra nghiệm thu
- Kiểm tra tự động xác nhận **11/11 script** trong `run_all.py` đều tồn tại và biên dịch cú pháp (`py_compile`) thành công không lỗi.
- Không tồn tại thư mục `.venv/` trong dự án; `.gitignore` đã loại trừ đầy đủ `.venv/`, `__pycache__/`, `*.pyc`.
