# Tóm tắt Giai đoạn 4: Xuất Dự đoán Out-of-Fold (`11_export_oof_predictions.py`)

## 1. Đã thay đổi / bổ sung gì?
- Tách `build_tuned_estimator()` sang module dùng chung [model_factory.py](../model_factory.py); cập nhật [10_c2_package_final_model.py](../10_c2_package_final_model.py) import lại hàm này để tránh lặp code.
- Tạo [11_export_oof_predictions.py](../11_export_oof_predictions.py):
  - Đọc mô hình tốt nhất và `best_params` từ `outputs/models/tuned_selection.json` (`Random Forest`, ngưỡng tối ưu F1 = `0.41`).
  - Dùng `outputs/processed/clean_coupon.csv` và `GroupKFold(5)` theo `profile_id`, fit `Pipeline([CouponFeatureTransformer(use_domain_features=True, scale=True), build_tuned_estimator(...)])` trên từng fold train và dự đoán xác suất trên fold giữ lại.
  - Xuất `outputs/tables/oof_predictions.csv` (12.610 dòng) và `outputs/tables/model_run.csv` (UTF-8-SIG).

## 2. Kết quả nghiệm thu
- Mỗi `offer_id` xuất hiện đúng 1 lần (`12.610` dòng), **0 người dùng trùng** giữa train và test ở cả 5 fold:
  - Fold 1: `AUC = 0.7893` | Fold 2: `0.7748` | Fold 3: `0.7775` | Fold 4: `0.7794` | Fold 5: `0.7435`.
- **OOF tổng hợp:** `ROC-AUC = 0.7721` (so với `CV_ROC_AUC_Mean = 0.7649` trong `tuned_selection.json`, độ lệch = **`0.0072 < 0.02`**), `Accuracy@0.50 = 0.7209`, `F1@0.50 = 0.7720`, `F1@0.41 = 0.7756`.

## 3. Ghi chú & Giả định
- Trong `model_run.csv` đã ghi rõ cảnh báo phương pháp luận: *"Tham số chọn bằng CV nên OOF này hơi lạc quan hơn holdout niêm phong"*.
- Nhờ dự đoán OOF hoàn toàn ngoài mẫu người dùng, Data Warehouse và Dashboard có thể phân tích calibration và độ chính xác theo từng phân khúc mà không bị sai lệch in-sample từ `final_model.joblib`.
