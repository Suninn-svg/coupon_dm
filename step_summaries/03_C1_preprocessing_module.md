# Tóm tắt Bước C1: Tách Module Tiền xử lý Dùng chung (`preprocessing.py`)

## 1. Đã thay đổi / bổ sung gì?
- Tạo module import chuẩn [preprocessing.py](file:///d:/Working/KTDL/DM_Project/preprocessing.py) (không bắt đầu bằng chữ số), gồm:
  - Các hàm độc lập: `normalize_column_names` (`passanger → passenger`), `assign_group_ids`, `clean_raw_dataframe`, `prepare_base_split`, `apply_ordinal_mappings`, `impute_and_ordinal_encode`, `add_domain_features`, `encode_and_scale`.
  - Lớp transformer chuẩn scikit-learn `CouponFeatureTransformer(BaseEstimator, TransformerMixin)` để lồng trực tiếp vào `Pipeline` / `CV` chống Data Leakage.
  - Lớp `CouponPredictor` nhận đầu vào thô (`dict`/`DataFrame`), kiểm tra schema & giá trị lạ và trả về xác suất `Y=1`.
  - Ghi chú kỹ thuật (B3) ngay trong docstring về nhược điểm của PCA trên dữ liệu nhị phân/one-hot và SMOTE trên dữ liệu gần cân bằng đã chuẩn hóa.
- Cập nhật [03_preprocessing_experiments.py](file:///d:/Working/KTDL/DM_Project/03_preprocessing_experiments.py) và [04_model_comparison.py](file:///d:/Working/KTDL/DM_Project/04_model_comparison.py) import trực tiếp từ `preprocessing.py` (không import file tên bắt đầu bằng số).

## 2. Kết quả kiểm tra nghiệm thu
- `python -c "import preprocessing"` chạy thành công (`CouponFeatureTransformer` và `CouponPredictor` đều sẵn sàng).
- Chạy lại `03_preprocessing_experiments.py` và đối chiếu kết quả trước/sau khi tách:
  - Kích thước 5 kịch bản giữ nguyên tuyệt đối: `S1 (87)`, `S2 (62)`, `S3 (35)`, `S3b (49)`, `S4 (35, Train=11.452, Test=2.522)`.
  - Tầm quan trọng đặc trưng khớp từng chữ số thập phân: `coupon_habit_x_exp = 0.065922` (MI `0.080333`), `coupon_habit_match = 0.046236` (MI `0.058296`).
  - Đối chiếu dự đoán với mô hình đã huấn luyện ở bước 04 trên tập Test sinh bởi module mới: `XGBoost AUC = 0.8373`, `CatBoost F1 = 0.8023` — **sai khác = 0**.
