# Tóm tắt Bước 19: Fix Lỗi Dark Theme Streamlit & Thêm Trang "Sơ đồ Data Warehouse" (ERD Tự sinh)

## 1. Fix lỗi hiển thị khi Streamlit chạy Dark Theme
- **Nguyên nhân:** CSS trước đó ép cứng nền sáng (`#F6F6F3` / `#FFFFFF`) cho sidebar, thẻ metric và khung app nhưng không khóa `base = "light"` trong `.streamlit/config.toml`; khi người dùng bật Dark Theme (trình duyệt hoặc Streamlit Cloud), chữ trắng của Dark Theme chồng lên nền trắng gây mờ không đọc được.
- **Khắc phục:**
  - Tạo [.streamlit/config.toml](../.streamlit/config.toml) khóa giao diện tối giản sáng dịu mặc định (`base = "light"`, `primaryColor = "#3D6B68"`, `backgroundColor = "#F6F6F3"`, `secondaryBackgroundColor = "#FFFFFF"`, `textColor = "#1F272D"`).
  - Chuyển toàn bộ CSS tùy chỉnh trong [dashboard/app.py](../dashboard/app.py) sang dùng biến theme của Streamlit (`var(--secondary-background-color)`, `var(--text-color)`, viền `rgba(128,128,128,0.22)`) và nền Plotly trong suốt (`rgba(0,0,0,0)`) để kể cả khi người dùng chủ động chuyển sang Dark Theme vẫn hiển thị sắc nét, tương phản rõ.

## 2. Trang "7. Sơ đồ Data Warehouse" & Module tự sinh ERD
- **Module [warehouse/erd.py](../warehouse/erd.py):**
  - `build_dot(source, tables=None, show_types=True) -> str`: nhận kết nối DuckDB đang mở (không đóng) hoặc đường dẫn file `.duckdb` (tự mở `read_only=True` rồi đóng); đọc cột/kiểu dữ liệu từ `information_schema.columns` theo `ordinal_position`; đọc PK/FK thật từ `duckdb_constraints()`; dùng PORT của Graphviz HTML table để mũi tên chỉ đúng hàng cột; tự động chuyển cơ chế dự phòng suy ra theo tên cột (`fact_*` ↔ cột đầu tiên của `dim_*`) kèm ghi chú nếu CSDL không khai báo FK; tô màu `fact_` xanh `#2A9D8F`, `dim_` cam `#E76F51`, bảng khác xám `#6C757D`; đặt `fact` nằm giữa các bảng `dim` trong bố cục `rankdir=LR`.
  - `describe_tables(source, tables=None) -> pd.DataFrame`: liệt kê Bảng, Cột, Kiểu dữ liệu, Khóa (PK/FK), Tham chiếu và `SELECT COUNT(*)`.
- **Quản lý kết nối dùng chung [warehouse/db.py](../warehouse/db.py):**
  - Bổ sung `get_duckdb_path()` (tính tương đối từ `Path(__file__).resolve().parent`, không hardcode đường dẫn tuyệt đối) và `get_connection(read_only=True)`.
  - [dashboard/app.py](../dashboard/app.py) bọc `get_connection(read_only=True)` bằng `@st.cache_resource` để tất cả 7 trang dùng chung **một kết nối DuckDB read-only duy nhất** trong tiến trình.
- **Khai báo khóa thật trong `warehouse/sql/01_schema.sql`:** Toàn bộ **6 quan hệ khóa ngoại đều là khóa thật** (không cần dùng cơ chế suy ra trên warehouse thật):
  1. `fact_coupon_offer.profile_id → dim_user_profile.profile_id`
  2. `fact_coupon_offer.context_id → dim_context.context_id`
  3. `fact_coupon_offer.coupon_id → dim_coupon.coupon_id`
  4. `fact_prediction.offer_id → fact_coupon_offer.offer_id`
  5. `fact_prediction.model_run_id → model_run.model_run_id`
  6. `dm_cluster.offer_id → fact_coupon_offer.offer_id`
- **Xuất sơ đồ & Kiểm thử:**
  - [scripts/export_erd.py](../scripts/export_erd.py) xuất `docs/star_schema.dot` (và tự render PNG/SVG nếu có lệnh `dot`).
  - [scripts/test_erd.py](../scripts/test_erd.py) kiểm thử đầy đủ cả khóa thật, cơ chế dự phòng suy ra, giữ mở kết nối, bỏ qua tên bảng không tồn tại và lược đồ thật `01_schema.sql`.
- **Cấu hình triển khai Streamlit Cloud:**
  - Sửa [.gitignore](../.gitignore): bỏ dòng chặn `warehouse/*.duckdb` (chỉ chặn `warehouse/*.duckdb.wal`) để file `warehouse/coupon_dw.duckdb` được đẩy lên GitHub.
  - `requirements.txt` đã ghim sẵn `duckdb==2.0.1`.

## 3. Việc người dùng cần làm thủ công khi đẩy lên GitHub / Streamlit Cloud
1. Nếu đang có cửa sổ Streamlit cũ chạy cục bộ giữ khóa ghi trên `warehouse/coupon_dw.duckdb`, tắt tiến trình cũ (`Ctrl+C`) rồi khởi chạy lại bằng `streamlit run dashboard/app.py` để áp dụng `.streamlit/config.toml` và chế độ `read_only=True`.
2. Đưa file DuckDB và các file mới lên Git:
   `git add .streamlit/config.toml .gitignore warehouse/coupon_dw.duckdb warehouse/db.py warehouse/erd.py dashboard/app.py scripts/export_erd.py scripts/test_erd.py docs/star_schema.dot`
   rồi `git commit` và `git push` để Streamlit Cloud tự cập nhật.
