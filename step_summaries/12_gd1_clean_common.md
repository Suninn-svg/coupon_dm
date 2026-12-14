# Tóm tắt Giai đoạn 1: Làm sạch Chung (`00_clean_common.py`) & Dọn Trùng lặp `06`

## 1. Đã thay đổi / bổ sung gì?
- Sao lưu 14 bảng baseline sang `outputs/baseline_before_refactor/` trước khi tái cấu trúc.
- Thêm `CLEAN_COUPON_PATH`, `WAREHOUSE_DIR`, `WAREHOUSE_SQL_DIR`, `USE_RULE_FEATURES = False` vào [config.py](../config.py).
- Thêm `load_clean_coupon()` và `label_missing_as_unknown(df)` vào [utils.py](../utils.py) để Warehouse và Khai thác luật dùng chung.
- Tạo [00_clean_common.py](../00_clean_common.py) tái sử dụng `assign_group_ids` và `clean_raw_dataframe` từ `preprocessing.py` để sinh `outputs/processed/clean_coupon.csv` (UTF-8-SIG).
- Dọn trùng lặp trong [06_a1_group_split.py](../06_a1_group_split.py): xóa bản tự định nghĩa `assign_group_ids` & tiền xử lý S2, import trực tiếp từ `preprocessing.py`.

## 2. Kết quả nghiệm thu & Đối chiếu trước/sau
- `outputs/processed/clean_coupon.csv`: **12.610 dòng × 27 cột**, `offer_id` duy nhất (`1..12610`), `source_row` ghi nhận dòng 1-based gốc, **567 `profile_id`** duy nhất, không còn `car`/`direction_opp`/`toCoupon_GEQ5min`.
- Giữ nguyên toàn bộ `NaN` ở 5 cột thói quen (không impute): `Bar=107`, `CoffeeHouse=217`, `CarryAway=150`, `RestaurantLessThan20=129`, `Restaurant20To50=189`.
- Phân bố `travel_time_bin`: `15-25min` (5.596), `5-15min` (5.551), `25min+` (1.463).
- Đối chiếu hồi quy `06_a1_group_split.py` với `outputs/baseline_before_refactor/group_split_comparison.csv`:
  - `Max AUC diff = 0.0` (đạt yêu cầu `<= 0.001`)
  - `Max F1 diff = 0.0`.

## 3. Giả định & Điều còn tồn tại
- Cột `age` trong `clean_coupon.csv` được ép sang chuỗi sạch (`"21"`, `"26"`, ..., `"50plus"`, `"below21"`) để tránh trộn kiểu `int`/`str` giữa Excel và CSV.
- Các script ML cũ (`03`, `06`, `08`, `09`) vẫn giữ tương thích hoàn toàn, chưa thay đổi kết quả phân chia hay đánh giá.
