# Tóm tắt Giai đoạn 6: Dashboard Streamlit 6 Trang đọc trực tiếp từ Data Warehouse

## 1. Đã thay đổi / bổ sung gì?
- Tạo [dashboard/app.py](../dashboard/app.py) kết nối trực tiếp Data Warehouse qua `warehouse.db.get_warehouse_engine()` (tuyệt đối không đọc CSV).
- Thiết kế đủ **6 trang** theo tông màu tối giản dịu mắt (`#F6F6F3` / `#3D6B68` / `#A35247`), mọi số liệu và nhận xét tính động từ truy vấn SQL:
  1. **Tổng quan:** KPI tỷ lệ chấp nhận, số lượt gợi ý, hồ sơ, xác suất OOF; cắt theo coupon, thời hạn, khoảng cách, giờ, thời tiết.
  2. **Hồ sơ người dùng:** Theo nhóm tuổi, thu nhập, Top 12 nghề nghiệp và theo cụm (`dm_cluster`).
  3. **Chất lượng dữ liệu:** So sánh trước/sau tiền xử lý (`stg_coupon_raw` vs `core_coupon_clean`, `dq_dataset_summary`, `dq_column_audit`, số lượng `'Unknown'`).
  4. **Hiệu quả mô hình:** Random Split vs Group Split (kèm `std`), Overfit Gap trước/sau tune, Feature Importance, đường cong ngưỡng Precision/Recall/F1 (`ml_threshold`), và hiệu chuẩn `v_calibration`.
  5. **Luật và Cụm:** Lọc động theo `rule_target`, `Confidence`, `Lift` trên `dm_rules` kèm diễn giải tự động + bảng tổng hợp cụm.
  6. **Dự đoán:** Form dựng tự động từ `outputs/models/model_schema.json` (dropdown `allowed_values`), gọi `CouponPredictor.predict_one` với ngưỡng mặc định `0.50` và ghi chú cảnh báo không dùng dòng gốc để minh họa độ chính xác (do mô hình cuối đã refit toàn bộ dữ liệu).
- Tích hợp **bộ lọc chung** trên thanh bên (Loại Coupon, Thời hạn, Khoảng cách) cho Trang 1 và Trang 2.

## 2. Kết quả kiểm thử
- Kiểm thử tự động bằng `streamlit.testing.v1.AppTest`: xác nhận không có lời gọi `read_csv`, cả **6/6 trang** render thành công không ngoại lệ và form Dự đoán Trang 6 submit trả kết quả mượt mà.
- Khởi chạy thực tế bằng lệnh: `streamlit run dashboard/app.py`.
