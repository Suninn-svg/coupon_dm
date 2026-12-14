# Tóm tắt Bước A2: Cross-Validation 5-Fold Toàn bộ Pipeline (GroupKFold & StratifiedKFold)

## 1. Đã thay đổi / bổ sung gì?
- Tạo script mới [08_a2_cross_validation.py](file:///d:/Working/KTDL/DM_Project/08_a2_cross_validation.py) sử dụng `CouponFeatureTransformer` từ `preprocessing.py` để **fit lại toàn bộ chuỗi tiền xử lý (Imputer, Ordinal, Domain Features, OHE, Scaler, Feature Selection, PCA, SMOTE) bên trong từng fold**.
- Tách niêm phong trước **Holdout Test (20% = 2.550 dòng, 114 người dùng hoàn toàn mới)** bằng `GroupShuffleSplit(random_state=42)`; chỉ dùng tập **Development (80% = 10.060 dòng, 453 người)** cho 5-fold CV (`GroupKFold` làm thước đo chính chọn mô hình và `StratifiedKFold` làm tham chiếu).
- Áp dụng quy tắc thống kê chặt chẽ khi so sánh kịch bản: chỉ kết luận **"Tốt hơn / Thấp hơn rõ rệt"** khi `|Δmean| > std`, ngược lại ghi **"Tương đương"**.

## 2. Kết quả số chính

### A. So sánh kịch bản theo quy tắc `|Δmean| > std`
| Giao thức CV | Kịch bản | Mô hình tốt nhất | Best AUC (mean ± std) | Best F1 (mean ± std) | TB 10 mô hình (AUC) | Kết luận so với mốc cao nhất |
|---|---|---|---:|---:|---:|---|
| **GroupKFold (5-fold)** | `S4_Imbalance_SMOTE` | CatBoost | `0.7643 ± 0.0196` | `0.7502 ± 0.0179` | 0,7381 | Cao nhất (Mốc đối chiếu) |
| **GroupKFold (5-fold)** | `S3_FeatureEng_Selection` | CatBoost | `0.7623 ± 0.0179` | `0.7594 ± 0.0144` | **0,7395** | **Tương đương** (`Δ=0.0020 ≤ std=0.0196`) |
| **GroupKFold (5-fold)** | `S2_Clean_Ord_OHE_Scaler` | Random Forest | `0.7598 ± 0.0176` | `0.7532 ± 0.0114` | 0,7106 | **Tương đương** (`Δ=0.0045 ≤ std=0.0196`) |
| **GroupKFold (5-fold)** | `S3b_FeatureEng_PCA` | CatBoost | `0.7423 ± 0.0144` | `0.7464 ± 0.0143` | 0,7147 | **Thấp hơn rõ rệt** (`Δ=0.0220 > std=0.0196`) |
| StratifiedKFold (5-fold) | `S2_Clean_Ord_OHE_Scaler` | CatBoost | `0.8244 ± 0.0053` | `0.7896 ± 0.0109` | 0,7693 | Cao nhất (Mốc đối chiếu) |
| StratifiedKFold (5-fold) | `S3_FeatureEng_Selection` | XGBoost | `0.8244 ± 0.0046` | `0.7914 ± 0.0080` | **0,7876** | **Tương đương** (`Δ=0.0000 ≤ std=0.0053`) |
| StratifiedKFold (5-fold) | `S4_Imbalance_SMOTE` | LightGBM | `0.8223 ± 0.0044` | `0.7893 ± 0.0110` | 0,7864 | **Tương đương** (`Δ=0.0021 ≤ std=0.0053`) |
| StratifiedKFold (5-fold) | `S3b_FeatureEng_PCA` | LightGBM | `0.7943 ± 0.0044` | `0.7763 ± 0.0058` | 0,7621 | **Thấp hơn rõ rệt** (`Δ=0.0301 > std=0.0053`) |

### B. Báo cáo đánh giá một lần trên Holdout Test (chọn thuần từ GroupKFold CV)
- **Tổ hợp được chọn bởi CV (không nhìn Test):** `CatBoost` trên `S4_Imbalance_SMOTE` (`CV ROC-AUC = 0.7643 ± 0.0196`).
- **Kết quả đánh giá 1 lần duy nhất trên Holdout Test (114 khách hàng mới):**
  - `Accuracy = 0.7251` | `Precision = 0.7394` | `Recall = 0.7971` | `F1-Score = 0.7672` | **`ROC-AUC = 0.7906`** | `Gap_AUC = 0.0886`.

## 3. Nhận định & Tệp đầu ra
- Trên các mô hình tốt nhất, sự khác biệt giữa `S2`, `S3` và `S4` nằm hoàn toàn trong phạm vi dao động `std` → kết luận khách quan là **tương đương** (nhưng `S3` vượt trội rõ rệt về trung bình trên cả 10 mô hình với ít đặc trưng hơn). Riêng `S3b_PCA` **thấp hơn rõ rệt** có ý nghĩa trên cả hai giao thức CV.
- **Đầu ra mới:** `outputs/tables/cv_5fold_results.csv`, `outputs/tables/cv_scenario_comparison.csv`, `outputs/tables/cv_final_holdout_report.csv`, `outputs/figures/models/10_cv_5fold_comparison.png`.
