# Tóm tắt Bước A3: Báo cáo Train vs Test và Độ chênh Overfit (Gap)

## 1. Đã thay đổi / bổ sung gì?
- Tạo script mới [07_a3_train_test_gap.py](file:///d:/Working/KTDL/DM_Project/07_a3_train_test_gap.py) đánh giá lại đầy đủ 5 kịch bản × 10 mô hình (50 tổ hợp) nhưng bổ sung các cột trên tập Train (`Train_Accuracy`, `Train_ROC_AUC`) và độ chênh (`Gap_Accuracy = Train - Test`, `Gap_ROC_AUC = Train - Test`).
- Không ghi đè file `model_comparison_full.csv` cũ; lưu bảng mới ra `outputs/tables/model_comparison_train_test_gap.csv` kèm biểu đồ `outputs/figures/models/09_train_test_overfit_gap.png`.

## 2. Kết quả số chính (Kịch bản `S2_Clean_Ord_OHE_Scaler`)

| Mô hình | Train Acc | Test Acc | Gap Acc | Train AUC | Test AUC | Gap AUC | Mức độ Overfit |
|---|---:|---:|---:|---:|---:|---:|---|
| KNN (`weights="distance"`) | 0,9983 | 0,6820 | **+0,3163** | 1,0000 | 0,7335 | **+0,2665** | Rất nặng (ghi nhớ mẫu train) |
| Extra Trees | 0,9524 | 0,7268 | +0,2256 | 0,9940 | 0,7907 | +0,2033 | Nặng |
| Random Forest | 0,9258 | 0,7387 | +0,1871 | 0,9855 | 0,8037 | +0,1818 | Nặng |
| Decision Tree | 0,8077 | 0,6804 | +0,1273 | 0,8982 | 0,7363 | +0,1619 | Khá nặng |
| XGBoost | 0,8837 | 0,7633 | +0,1204 | 0,9560 | **0,8373** | +0,1187 | Trung bình – khá |
| LightGBM | 0,8642 | 0,7494 | +0,1148 | 0,9433 | 0,8287 | +0,1146 | Trung bình – khá |
| MLPClassifier | 0,8080 | 0,7165 | +0,0915 | 0,8862 | 0,7794 | +0,1068 | Trung bình |
| CatBoost | 0,8521 | **0,7665** | +0,0856 | 0,9318 | 0,8305 | +0,1013 | Trung bình (ổn định nhất trong boosting) |
| Logistic Regression | 0,6851 | 0,6757 | +0,0094 | 0,7380 | 0,7184 | +0,0195 | Không overfit (high bias) |
| Naive Bayes | 0,6368 | 0,6221 | +0,0147 | 0,6708 | 0,6555 | +0,0152 | Không overfit (high bias) |

## 3. Nhận định & Tệp đầu ra
- Các mô hình cây/bagging mặc định đạt điểm Train rất cao (0,93–0,99) nhưng chênh lệch Train–Test lớn (+0,10 đến +0,20 trên Random Split và lên tới +0,17–0,22 trên Group Split ở A1). Đây là cơ sở trực tiếp để thực hiện **Nhóm B1** nhằm siết tham số chống overfit (`max_depth`, `min_child_weight`, `reg_lambda`, `reg_alpha`, `subsample`, `colsample_bytree`).
- **Đầu ra mới:** `outputs/tables/model_comparison_train_test_gap.csv`, `outputs/figures/models/09_train_test_overfit_gap.png`.
