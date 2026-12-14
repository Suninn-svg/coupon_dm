# Tóm tắt Giai đoạn 5: Xây dựng Data Warehouse Chuẩn SQL (`12_build_warehouse.py`)

## 1. Đã thay đổi / bổ sung gì?
- Tạo package [warehouse/db.py](../warehouse/db.py) đọc `WAREHOUSE_URL` từ biến môi trường, mặc định `duckdb:///warehouse/coupon_dw.duckdb` (đổi sang PostgreSQL chỉ cần đổi `WAREHOUSE_URL`).
- Tách toàn bộ DDL/DML sang 4 file SQL chuẩn ANSI (chữ thường toàn bộ cột để tương thích cả DuckDB & PostgreSQL) trong `warehouse/sql/`:
  - `01_schema.sql`: `stg_coupon_raw`, `core_coupon_clean`, `dim_user_profile`, `dim_context`, `dim_coupon`, `fact_coupon_offer`, `model_run`, `fact_prediction`, `dm_rules`, `dm_cluster`, `dq_column_audit`, `dq_dataset_summary`, `ml_model_metrics`, `ml_feature_importance`, `ml_threshold`.
  - `02_dims.sql`: sinh `dim_user_profile` (567), `dim_context`, `dim_coupon` từ `core_coupon_clean`.
  - `03_fact.sql`: sinh `fact_coupon_offer` nối khóa ngoại sang 3 bảng Dimension.
  - `04_views.sql`: tạo `v_offer_wide` và `v_calibration` (chia 10 khoảng xác suất 0.1 so với tỷ lệ chấp nhận thực tế).
- Tạo [12_build_warehouse.py](../12_build_warehouse.py) (chạy lại idempotent nhiều lần) và [scripts/test_warehouse.py](../scripts/test_warehouse.py).

## 2. Kết quả kiểm thử (`scripts/test_warehouse.py`)
- Số dòng khớp tuyệt đối: `stg_coupon_raw=12.684`, `core_coupon_clean=12.610`, `fact_coupon_offer=12.610`, `dim_user_profile=567`, `fact_prediction=12.610`, `dm_cluster=12.610`, `v_offer_wide=12.610`.
- Khóa ngoại & tính duy nhất: **0 khóa ngoại mồ côi** trên cả 6 quan hệ FK; **0 `offer_id` trùng lặp**.
- Đối chiếu tỷ lệ `accepted`: DW = `0.567565` vs Pandas = `0.567565` (`diff = 0.00e+00`).
- Các bảng phân tích: `v_calibration` tổng `12.610`, `dm_rules = 12.165`, `ml_model_metrics = 137`, `ml_feature_importance = 92`, `ml_threshold = 81`.

## 3. Giả định & Điều còn tồn tại
- Toàn bộ tên cột trong SQL được chuẩn hóa chữ thường (`maritalstatus`, `bar`, `tocoupon_geq15min`, `y`, ...) để đảm bảo không gặp lỗi quoting khác biệt giữa DuckDB và PostgreSQL.
- Sau GĐ7 (bổ sung baseline "luôn chấp nhận" & `split_protocol`), `12_build_warehouse.py` sẽ được chạy lại để cập nhật đầy đủ vào `ml_model_metrics`.
