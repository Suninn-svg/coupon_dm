# Tóm tắt Bước E: Cập nhật Báo cáo Word (`.docx`) & Phần Hạn chế và Thảo luận

## 1. Đã thay đổi / bổ sung gì?
- Cập nhật toàn diện [05_generate_word_report.py](file:///d:/Working/KTDL/DM_Project/05_generate_word_report.py) và xuất lại báo cáo Word [docs/Bao_Cao_Do_An_Khai_Thac_Du_Lieu.docx](file:///d:/Working/KTDL/DM_Project/docs/Bao_Cao_Do_An_Khai_Thac_Du_Lieu.docx).
- Bổ sung trọn vẹn **Chương 6** trình bày các kết quả nâng cao từ Nhóm A, B, C:
  - `6.1` Group Split vs Random Split (`group_split_comparison.csv` + `08_group_split_vs_random_split.png`).
  - `6.2` Cross-Validation 5-Fold (`GroupKFold` & `StratifiedKFold`), quy tắc so sánh theo `std` (`|Δmean| > std`) và báo cáo 1 lần trên Holdout Test (`cv_scenario_comparison.csv`, `cv_final_holdout_report.csv`, `10_cv_5fold_comparison.png`).
  - `6.3` Phân tích Train vs Test & Overfit Gap (`model_comparison_train_test_gap.csv` + `09_train_test_overfit_gap.png`).
  - `6.4` Tinh chỉnh siêu tham số chống overfit bằng `GroupKFold` (`hyperparameter_tuning.csv` + `11_hyperparameter_tuning_gap.png`) và phân tích ngưỡng quyết định (`07_threshold_analysis.png`).
  - `6.5` Đóng gói mô hình cuối `final_model.joblib`, `model_schema.json`, metadata phiên bản môi trường và mã mẫu `predict_one(...)`.
- Bổ sung mục **7.1. Hạn chế và Thảo luận (Nhóm E)** nêu rõ đầy đủ 3 điểm trọng tâm:
  1. Dữ liệu có nhiều tình huống trên mỗi người trả lời (trung bình 22,2 dòng/người); chia ngẫu nhiên gây trùng ~560/567 người giữa Train & Test nên điểm lạc quan (~0,83–0,84 AUC), so với thực tế trên khách mới ở Group Split (~0,75–0,77 AUC).
  2. Mô hình cuối cùng được chọn thuần bằng Cross-Validation (`GroupKFold`) chứ không bằng tập Test; nêu rõ độ lệch chuẩn `std` (`±0,014 – 0,021`) phản ánh dao động giữa các nhóm khách mới.
  3. Cột `group_id` gom từ 13 cột thông tin cá nhân (trước khi bỏ `car`, coi `NaN` là một giá trị) là phép xấp xỉ cho "cùng một người" do dữ liệu không có `user_id` thật.
- Bổ sung giải thích kỹ thuật **B3** (nhược điểm PCA trên biến nhị phân/one-hot và SMOTE sinh giá trị liên tục trên OHE đã chuẩn hóa).

## 2. Kết quả kiểm tra nghiệm thu
- Tệp `docs/Bao_Cao_Do_An_Khai_Thac_Du_Lieu.docx` tạo thành công không lỗi: **6,15 MB**, **169 đoạn văn**, **26 bảng số liệu**, nhúng đầy đủ **22 biểu đồ PNG độ phân giải 300 DPI**.
