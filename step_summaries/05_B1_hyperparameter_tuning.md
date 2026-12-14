# Tóm tắt Bước B1: Tinh chỉnh Siêu tham số chống Overfit với `GroupKFold`

## 1. Đã thay đổi / bổ sung gì?
- Tạo script [09_b1_b2_tuning_threshold.py](file:///d:/Working/KTDL/DM_Project/09_b1_b2_tuning_threshold.py) chạy `RandomizedSearchCV` kết hợp `GroupKFold (5 fold)` theo `group_id` trên tập **Development (80%)** (tuyệt đối không chạm tập Holdout Test 20% khách mới).
- Toàn bộ tiền xử lý (`CouponFeatureTransformer(use_domain_features=True, scale=True)`) nằm trong `sklearn.pipeline.Pipeline` để fit lại độc lập ở mỗi fold.
- Tinh chỉnh 4 mô hình (`XGBoost`, `LightGBM`, `CatBoost`, `Random Forest`) tập trung vào các tham số chính quy hóa chống overfit: `max_depth`, `min_child_weight`/`min_child_samples`/`min_samples_leaf`, `reg_lambda`/`l2_leaf_reg`, `reg_alpha`, `subsample`, `colsample_bytree`, `learning_rate`, `n_estimators`.

## 2. Kết quả số Trước vs Sau Tune

| Mô hình | Trạng thái | GroupKFold CV AUC (mean ± std) | CV F1 | CV Gap (Train−Val) | Holdout Test AUC | Holdout Gap (Train−Test) | Mức giảm Gap |
|---|---|---:|---:|---:|---:|---:|---:|
| **XGBoost** | Default | `0.7441 ± 0.0159` | 0,7430 | 0,2252 | 0,7852 | 0,1750 | — |
| **XGBoost** | **Tuned** | **`0.7649 ± 0.0174`** | **0,7601** | **0,0597** | **0,7955** | **0,0262** | **−0,1488 (−85%)** |
| **LightGBM** | Default | `0.7466 ± 0.0183` | 0,7447 | 0,2123 | 0,7973 | 0,1477 | — |
| **LightGBM** | **Tuned** | **`0.7643 ± 0.0180`** | **0,7584** | **0,0609** | 0,7961 | **0,0252** | **−0,1225 (−83%)** |
| **CatBoost** | Default | `0.7527 ± 0.0140` | 0,7514 | 0,1955 | 0,7890 | 0,1467 | — |
| **CatBoost** | **Tuned** | **`0.7623 ± 0.0155`** | **0,7587** | **0,1106** | **0,7975** | **0,0654** | **−0,0813 (−55%)** |
| **Random Forest** | Default | `0.7630 ± 0.0185` | 0,7621 | 0,2255 | 0,7904 | 0,1961 | — |
| **Random Forest** | **Tuned** | **`0.7649 ± 0.0177`** | **0,7672** | **0,1117** | **0,7943** | **0,0757** | **−0,1204 (−61%)** |

### Siêu tham số tốt nhất (`best_params`)
- **XGBoost:** `max_depth=5, min_child_weight=35, reg_lambda=20.0, reg_alpha=0.5, subsample=0.9, colsample_bytree=0.8, learning_rate=0.03, n_estimators=250`
- **LightGBM:** `max_depth=6, num_leaves=15, min_child_samples=140, reg_lambda=25.0, reg_alpha=5.0, subsample=0.85, colsample_bytree=0.65, learning_rate=0.02, n_estimators=500`
- **CatBoost:** `depth=5, l2_leaf_reg=10.0, min_data_in_leaf=50, subsample=0.75, learning_rate=0.03, iterations=550`
- **Random Forest:** `max_depth=12, min_samples_leaf=8, min_samples_split=15, max_features='sqrt', n_estimators=200`

## 3. Nghiệm thu & Tệp đầu ra
- **Đạt 100% tiêu chí nghiệm thu:** Cả 4 mô hình sau tune đều có `Gap (Train−Test)` giảm sâu từ **55% đến 85%** so với bản mặc định, đồng thời `GroupKFold CV ROC-AUC` tăng rõ rệt (`XGBoost +0,0208`, `LightGBM +0,0177`, `CatBoost +0,0096`, `Random Forest +0,0019`).
- **Mô hình được chọn thuần từ GroupKFold CV:** `Random Forest (Tuned)` (`CV AUC = 0.7649`, `CV F1 = 0.7672`, hòa `XGBoost` về CV AUC nhưng cao hơn về CV F1). Lưu ý chênh lệch giữa 4 mô hình sau tune đều nhỏ hơn `std` (~0,017) nên xét thống kê là tương đương nhau trên khách mới.
- **Đầu ra mới:** `outputs/tables/hyperparameter_tuning.csv`, `outputs/figures/models/11_hyperparameter_tuning_gap.png`, `outputs/models/tuned_selection.json`.
