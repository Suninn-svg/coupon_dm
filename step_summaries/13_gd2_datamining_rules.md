# Tóm tắt Giai đoạn 2 (và GĐ3 tùy chọn): Nối Khai thác Luật vào `clean_coupon.csv`

## 1. Đã thay đổi / bổ sung gì?
- Sửa [02_datamining_rules.py](../02_datamining_rules.py):
  - Đọc trực tiếp `outputs/processed/clean_coupon.csv` (12.610 dòng) qua `load_clean_coupon()`, xóa bỏ hoàn toàn đoạn tự sửa `passanger`, tự bỏ cột và tự lọc trùng lặp.
  - Dùng chung `label_missing_as_unknown(df)` từ `utils.py` cho 5 cột thói quen và dùng sẵn `travel_time_bin`.
  - Bổ sung rõ trong docstring: luật kết hợp và phân cụm trong script này dùng cho **INSIGHT mô tả** (Warehouse/Dashboard), không đưa vào mô hình dự đoán nên khai thác trên toàn bộ 12.610 giao dịch là hợp lệ.
  - Xuất thêm 2 bảng mới cho Data Warehouse (không xóa file cũ):
    - `outputs/tables/dm_rules_all.csv`: **12.165 luật** (`507` luật `Y=1`, `30` luật `Y=0`, `11.628` luật `"khác"`), đầy đủ cột `antecedents, consequents, support, confidence, lift, rule_target, min_support`.
    - `outputs/tables/dm_cluster_assignments.csv`: **12.610 dòng** (`offer_id` duy nhất 1..12610, `cluster_id`, `algorithm = KMeans_k3`).
- Tạo script tùy chọn [13_rule_features_experiment.py](../13_rule_features_experiment.py) gắn cờ `config.USE_RULE_FEATURES = False` (mặc định tắt, thoát sớm kèm thông báo rõ ràng).

## 2. Đối chiếu số liệu Trước vs Sau (so với `outputs/baseline_before_refactor/`)
| Chỉ tiêu | Trước (Raw 12.684 dòng) | Sau (`clean_coupon.csv` 12.610 dòng) | Giải thích chênh lệch |
|---|---:|---:|---|
| Số giao dịch | 12.684 | **12.610** | Đã bỏ 74 dòng trùng ở GĐ1 |
| Tập phổ biến (`min_sup=0.10`) | 2.787 | 2.793 | Sai khác nhỏ do mẫu số giảm 74 dòng |
| Số luật `Y=1` (`Conf≥70%, Lift>1.2`) | 516 | 507 | Sai khác nhẹ gần biên `min_support=0.03` |
| Số luật `Y=0` (`Conf≥70%, Lift>1.2`) | 30 | **30** | Giữ nguyên tuyệt đối |
| Top 1 luật `Y=1` (Conf / Lift) | `89.19%` / `1.5691` | `89.19%` / `1.5715` | Thứ hạng & Confidence giữ nguyên |
| Top 1 luật `Y=0` (Conf / Lift) | `88.79%` / `2.0574` | `88.79%` / `2.0532` | Thứ hạng & Confidence giữ nguyên |
| Hồ sơ 3 cụm K-Means (`k=3`) | `4545 / 3444 / 4621` | **`4545 / 3444 / 4621`** | Khớp tuyệt đối 100% |

## 3. Điều còn tồn tại / Giả định
- Trong `run_customer_clustering`, 5 cột tần suất được điền tạm bằng mode của toàn tập để tính khoảng cách Euclidean cho K-Means khám phá (chỉ dùng cho mục đích mô tả phân khúc, không dùng làm đặc trưng huấn luyện mô hình).
