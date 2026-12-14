# Tóm tắt Giao diện Người dùng Hợp nhất bằng Streamlit (`dashboard/app.py`)

## 1. Thay đổi kiến trúc giao diện
- Đã loại bỏ hoàn toàn giao diện FastAPI cũ (`app.py`, `web/`, và `fastapi`/`uvicorn` khỏi `requirements.txt`).
- Hợp nhất toàn bộ chức năng dự đoán (nhập tay từng thông số + tải file CSV hàng loạt) cùng 5 trang phân tích Data Warehouse vào một ứng dụng **Streamlit** duy nhất tại [dashboard/app.py](../dashboard/app.py).
- **Phong cách tối giản, dịu mắt:** nền ấm nhẹ `#F6F6F3`, thẻ trắng viền mảnh `#E5E6E0`, chữ than `#1F272D`, xanh rêu trầm `#3D6B68` (chấp nhận) và đất nung dịu `#A35247` (từ chối).

## 2. Các chức năng chính trong Trang 6 (`6. Dự đoán (Nhập tay & CSV)`)
- **Tab Nhập tay từng thông số:**
  - Form dựng tự động 22 cột đầu vào từ `outputs/models/model_schema.json` chia 4 nhóm.
  - 3 nút chọn nhanh tình huống mẫu (*Dễ chấp nhận*, *Dễ từ chối*, *Trung tính*).
  - Thanh trượt ngưỡng quyết định (mặc định `0.50`, hiển thị gợi ý ngưỡng tối ưu F1 = `0.41` từ CV).
  - Hiển thị xác suất `P(Y=1)`, nhãn dự đoán, thanh tiến độ, tín hiệu ngữ cảnh và 4 KPI độ đo thực tế của mô hình đang nạp.
- **Tab Tải file CSV:**
  - Nút tải **CSV mẫu (30 dòng)** sinh trực tiếp từ Data Warehouse (`v_offer_wide`), giữ nguyên nguyên tắc Dashboard không đọc file CSV báo cáo.
  - Upload `.csv` dự đoán hàng loạt qua `CouponPredictor.predict_proba`, hiển thị KPI tổng hợp, biểu đồ phân bố xác suất, bảng lọc kết quả và nút tải kết quả `.csv`.
  - Nếu file CSV tải lên có cột nhãn thực tế `Y`, hệ thống tự động tính và hiển thị ngay **Accuracy, Precision, Recall, F1-Score, ROC-AUC** và **Confusion Matrix**.

## 3. Cách khởi chạy
```powershell
streamlit run dashboard/app.py
```
