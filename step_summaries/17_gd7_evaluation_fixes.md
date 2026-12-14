# Tóm tắt Giai đoạn 7: Hoàn thiện Baseline, Ngưỡng mặc định `0.5`, `split_protocol` & Báo cáo Word

## 1. Đã thay đổi / bổ sung gì?
- **7.1 Baseline "luôn dự đoán chấp nhận (`Y=1`)":**
  - Thêm `Always Accept (Baseline)` (`DummyClassifier(strategy="constant", constant=1)`) vào [06_a1_group_split.py](../06_a1_group_split.py) và [08_a2_cross_validation.py](../08_a2_cross_validation.py) (`cv_final_holdout_report.csv`).
  - Chạy lại `06_a1_group_split.py` và `12_build_warehouse.py` để nạp đầy đủ vào `ml_model_metrics`.
- **7.2 Ngưỡng mặc định `0.5` cho `CouponPredictor.predict_one`:**
  - Cập nhật `CouponPredictor.predict_one` và `CouponPredictor.predict` trong [preprocessing.py](../preprocessing.py) dùng ngưỡng mặc định `0.50`, vẫn giữ `optimal_threshold_f1` (`0.41`) trong `metadata` và kết quả trả về như một tùy chọn.
  - Chạy lại `10_c2_package_final_model.py` và cập nhật [scripts/smoke_test.py](../scripts/smoke_test.py) kiểm chứng `threshold_used == 0.5` mặc định + tùy chọn truyền `optimal_threshold`.
- **7.3 Cột `split_protocol`:**
  - Thêm cột `split_protocol = "random_split_reference"` vào [04_model_comparison.py](../04_model_comparison.py), [07_a3_train_test_gap.py](../07_a3_train_test_gap.py), `model_comparison_full.csv` và `model_comparison_train_test_gap.csv` (giữ nguyên 100% số liệu cũ).
- **7.4 Báo cáo Word (`05_generate_word_report.py`):**
  - Ghi rõ cả **4 mô hình sau tinh chỉnh đều hòa nhau trong sai số CV** (`XGBoost 0.7649 ± 0.0174`, `Random Forest 0.7649 ± 0.0177`, `LightGBM 0.7643 ± 0.0180`, `CatBoost 0.7623 ± 0.0155`, chênh tối đa `0.0026 ≪ std ≈ 0.017`); mô hình đóng gói được chọn theo CV cao nhất.
  - Bổ sung mục **6.6** trình bày sơ đồ kiến trúc pipeline mới và bảng lược đồ Data Warehouse Star Schema.

## 2. Kết quả số chính & Đối chiếu hồi quy
- **Baseline luôn chấp nhận (GroupKFold 5-fold):** `Accuracy = 0.5676 ± 0.0222`, `F1 = 0.7239 ± 0.0181`, `ROC-AUC = 0.5000 ± 0.0000`.
- **Baseline luôn chấp nhận (Holdout Test 114 khách mới):** `Accuracy = 0.5682`, `F1 = 0.7247`, `ROC-AUC = 0.5000` (mô hình chọn từ CV đạt `Accuracy = 0.7251`, `F1 = 0.7672`, `ROC-AUC = 0.7906`).
- **Smoke Test (`scripts/smoke_test.py`):** Đạt 100%, `threshold_used = 0.5`, `Max diff batch = 2.22e-16`.
- **Đối chiếu hồi quy với `outputs/baseline_before_refactor/`:** Sai khác `ROC-AUC` của tất cả các bảng `04`, `06`, `07`, `08`, `09` đều bằng **`0.000000`** (`<= 0.001`).
