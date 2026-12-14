# Tóm tắt Bước B2 & B3: Phân tích Ngưỡng Quyết định và Giải thích PCA / SMOTE

## 1. Bước B2: Phân tích ngưỡng quyết định (Decision Threshold Analysis)
- Sử dụng xác suất dự đoán **Out-of-Fold (OOF)** từ `GroupKFold (5 fold)` trên tập Development của mô hình thắng CV (`Random Forest Tuned`) để quét ngưỡng `t ∈ [0.10, 0.90]` bước `0.01` — tuyệt đối không dùng tập Holdout Test để chọn ngưỡng.
- **Kết quả chọn ngưỡng:**
  - Ngưỡng tối ưu F1 trên OOF CV: **`t = 0.41`** (`OOF F1 = 0.7721`).
  - Đối chiếu trên tập Holdout Test (114 khách hàng mới):
    | Ngưỡng | Holdout Accuracy | Holdout Precision | Holdout Recall | Holdout F1-Score |
    |---:|---:|---:|---:|---:|
    | Mặc định `0.50` | **0,7290** | **0,7291** | 0,8323 | 0,7773 |
    | Tối ưu F1 từ CV (`0.41`) | 0,7216 | 0,6977 | **0,8999** | **0,7860 (+0,0087)** |
- **Ghi chú thực tiễn:** Ngưỡng mặc định `0.50` chỉ là một lựa chọn; nếu doanh nghiệp muốn tối đa hóa F1 / độ bao phủ khách hàng tiềm năng (Recall ~90%) có thể hạ ngưỡng xuống `0.41`, ngược lại nếu muốn tiết kiệm chi phí phát mã giảm giá (ưu tiên Precision) thì có thể nâng ngưỡng lên `0.55 – 0.65`.
- **Đầu ra mới:** `outputs/figures/models/07_threshold_analysis.png`, `outputs/tables/threshold_analysis.csv`.

## 2. Bước B3: Giải thích kỹ thuật (đã ghi chú trong `preprocessing.py` và Báo cáo)
1. **Vì sao PCA (`S3b`) kém hơn rõ rệt so với chọn lọc đặc trưng (`S3`)?**
   - Phần lớn các cột sau tiền xử lý là biến nhị phân / One-Hot (`0/1`). Phép chiếu trực giao tuyến tính của PCA trộn các biến rời rạc thành tổ hợp liên tục, phá vỡ cấu trúc phân tách song song trục tọa độ (axis-aligned splits) mà các mô hình cây (`Decision Tree`, `Random Forest`, `XGBoost`, `LightGBM`, `CatBoost`) dựa vào, đồng thời làm mất hoàn toàn khả năng giải thích đặc trưng.
2. **Vì sao SMOTE (`S4`) không cải thiện F1-Score?**
   - Tập dữ liệu vốn gần cân bằng (**56,8% `Y=1` vs 43,2% `Y=0`**) và `Y=1` thực chất là lớp đa số, nên cân bằng lớp đẩy ranh giới ra xa `Y=1` làm giảm Recall của `Y=1`.
   - Quan trọng hơn, việc nội suy tuyến tính SMOTE trên không gian đặc trưng One-Hot đã chuẩn hóa `StandardScaler` tạo ra các mẫu tổng hợp có giá trị liên tục không còn tương ứng với trạng thái `0/1` hợp lệ của biến phân loại.
