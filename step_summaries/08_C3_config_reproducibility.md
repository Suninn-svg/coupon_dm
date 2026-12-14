# Tóm tắt Bước C3: Chuẩn hóa Cấu hình, Đường dẫn Tương đối & Khả năng Tái lập

## 1. Đã thay đổi / bổ sung gì?
- **Ghim phiên bản chính xác trong [requirements.txt](file:///d:/Working/KTDL/DM_Project/requirements.txt):** Khóa toàn bộ 15 thư viện đang dùng (`pandas==3.1.2`, `numpy==2.5.5`, `scikit-learn==1.9.1`, `xgboost==3.4.1`, `lightgbm==4.7.0`, `catboost==1.2.10`, `imbalanced-learn==0.14.2`, `mlxtend==0.25.0`, `openpyxl==3.1.5`, `seaborn==0.13.2`, `matplotlib==3.10.8`, `scipy==1.18.1`, `joblib==1.6.0`, `tabulate==0.10.0`, `python-docx==1.2.0`).
- **Đường dẫn tương đối (Relative Paths):** Cập nhật [04_model_comparison.py](file:///d:/Working/KTDL/DM_Project/04_model_comparison.py), `outputs/models/saved_models_summary.json` và `outputs/tables/saved_models_index.csv` lưu đường dẫn tương đối chuẩn POSIX (`outputs/models/...`) so với `PROJECT_ROOT`, loại bỏ hoàn toàn đường dẫn tuyệt đối `D:\Working\...`.
- **Metadata môi trường:** Ghi đầy đủ phiên bản `python`, `scikit_learn`, `xgboost`, `lightgbm`, `catboost`, `pandas`, `numpy`, `joblib` và thời điểm huấn luyện `trained_at` (ISO 8601) vào cả `final_model.joblib`, `model_schema.json` và `saved_models_summary.json`.
- **Dọn gọn thư mục mô hình:** Xóa thư mục thừa `outputs/models/all_models_best_scenario/` (~32 MB), chỉ giữ các tệp thiết yếu: `final_model.joblib`, `model_schema.json`, `tuned_selection.json`, `preprocessors.joblib`, `best_model_roc_auc.joblib`, `best_model_f1.joblib`, `best_per_scenario/` (5 file) và `saved_models_summary.json`.

## 2. Kết quả kiểm tra nghiệm thu
- Không còn bất kỳ đường dẫn tuyệt đối nào trong `saved_models_summary.json`, `saved_models_index.csv` và `model_schema.json`.
- Đầy đủ metadata phiên bản và ngày huấn luyện trong mọi tệp siêu dữ liệu mô hình.
