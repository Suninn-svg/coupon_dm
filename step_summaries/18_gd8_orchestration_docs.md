# Tóm tắt Giai đoạn 8: Điều phối Pipeline (`run_all.py`), Tài liệu (`README.md`) & Dọn dẹp

## 1. Đã thay đổi / bổ sung gì?
- Cập nhật [run_all.py](../run_all.py) theo đúng thứ tự mới (15 bước mặc định):
  `00_clean_common → 01 → 02 → 03 → 04 → 06 → 07 → 08 → 09 → 10 → smoke_test → 11_export_oof_predictions → 12_build_warehouse → scripts/test_warehouse → 05_generate_word_report`
  (tự động chèn `13_rule_features_experiment.py` khi `config.USE_RULE_FEATURES = True`), dừng ngay và báo lỗi rõ ràng ra `stderr` nếu một bước thất bại.
- Tạo [README.md](../README.md) gồm: sơ đồ luồng dữ liệu, hướng dẫn cài đặt & chạy từng bước, cách đổi `WAREHOUSE_URL` từ DuckDB sang PostgreSQL (`psycopg2-binary` tùy chọn), cách khởi chạy Streamlit Dashboard (`streamlit run dashboard/app.py`) và ứng dụng FastAPI (`python app.py`).
- Cập nhật [requirements.txt](../requirements.txt) ghim phiên bản chính xác cho toàn bộ thư viện mới (`SQLAlchemy==2.0.49`, `duckdb==2.0.1`, `duckdb-engine==0.17.0`, `streamlit==1.56.0`, `plotly==6.7.0`, `fastapi==0.165.2`, `uvicorn==0.55.0`).
- Cập nhật [.gitignore](../.gitignore) thêm `warehouse/*.duckdb` và `warehouse/*.duckdb.wal` (cùng `.venv/`, `__pycache__/`, `*.pyc`).
- Cập nhật [00_INDEX.md](00_INDEX.md) toàn bộ sang **đường dẫn tương đối** (không còn `file:///d:/...`).

## 2. Kết quả kiểm tra nghiệm thu
- Toàn bộ **15/15 script** trong `run_all.py` đều tồn tại và biên dịch cú pháp sạch (`py_compile`).
- `scripts/test_warehouse.py` và `scripts/smoke_test.py` đều đạt 100%.
- Dashboard Streamlit 6 trang kiểm thử sạch sau khi nạp lại Data Warehouse phiên bản cuối.
