# Tóm tắt Bước C2: Đóng gói Pipeline Hoàn chỉnh (`final_model.joblib`) & Smoke Test

## 1. Đã thay đổi / bổ sung gì?
- Tạo script [10_c2_package_final_model.py](file:///d:/Working/KTDL/DM_Project/10_c2_package_final_model.py):
  - Đọc lựa chọn mô hình tốt nhất theo `GroupKFold CV` (A2) và siêu tham số đã tinh chỉnh chống overfit (B1) từ `outputs/models/tuned_selection.json` (`Random Forest Tuned`, ngưỡng tối ưu F1 = `0.41`).
  - Lắp ghép `sklearn.pipeline.Pipeline` đầy đủ (`CouponFeatureTransformer(use_domain_features=True, scale=True)` + `RandomForestClassifier(n_estimators=200, max_depth=12, min_samples_leaf=8, min_samples_split=15, max_features='sqrt')`).
  - Refit trên toàn bộ dữ liệu sau bỏ trùng lặp (**12.610 dòng**) trước khi đóng gói phục vụ demo (ghi rõ `refit_on_full_data: true` và tách biệt khỏi điểm `CV` / `Holdout` trong metadata).
  - Bọc trong lớp `CouponPredictor` (thuộc `preprocessing.py`) nhận đầu vào thô dạng `dict` đơn lẻ hoặc `DataFrame` (tự động sửa `passanger → passenger`, kiểm tra schema & chặn giá trị lạ bằng `ValueError` rõ ràng), lưu bằng `joblib` ra `outputs/models/final_model.joblib`.
  - Xuất `outputs/models/model_schema.json` chứa đủ **22 cột đầu vào**, kiểu dữ liệu (`str`/`int`), `nullable` và danh sách `allowed_values` cho giao diện demo tạo dropdown.
- Tạo script kiểm thử [scripts/smoke_test.py](file:///d:/Working/KTDL/DM_Project/scripts/smoke_test.py).

## 2. Sự cố đã bắt được qua Smoke Test & cách xử lý
- Khi chạy smoke test lần đầu trên `pandas 3.1.2`, cột `age` từ `dict` đơn lẻ có giá trị số nguyên `21` (`int64`) bị lỗi `LossySetitemError` khi gán chuỗi `'21'` ngược vào cùng cột. Đã khắc phục dứt điểm trong `CouponPredictor._validate_and_to_df()` bằng cách ép cột về `object` trước khi gán chuỗi chuẩn hóa.

## 3. Kết quả nghiệm thu (`python scripts/smoke_test.py`)
- So khớp 20 dòng đầu dữ liệu gốc (`in-vehicle-coupon-recommendation.xlsx`) với xác suất từ pipeline lúc huấn luyện:
  - **Sai khác batch (`predict_proba`):** `2.22e-16` (**< `1e-6`**).
  - **Sai khác từng dòng (`predict_one` dạng `dict`):** `4.59e-07` (**< `1e-6`**).
- Kiểm tra 4 ca đầu vào bất hợp lệ:
  - `destination="Mars"` → báo `ValueError` rõ ràng.
  - `temperature=999` → báo `ValueError` rõ ràng.
  - Thiếu cột `coupon` → báo `ValueError` rõ ràng.
  - `weather=None` → báo `ValueError` rõ ràng.
- **Đầu ra mới:** `outputs/models/final_model.joblib`, `outputs/models/model_schema.json`, `outputs/models/smoke_test_reference.json`, `scripts/smoke_test.py`.
