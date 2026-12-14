"""Kiểm thử tự động cho module sinh sơ đồ ER `warehouse/erd.py`.

Kiểm tra:
1. DuckDB tạm CÓ khai báo PRIMARY KEY & FOREIGN KEY thật (1 fact + 3 dim):
   - build_dot trả về chuỗi DOT hợp lệ, số mũi tên đúng = 3, dùng khóa ngoại thật (không có ghi chú suy ra).
   - Truyền kết nối DuckDB đã mở -> KHÔNG bị đóng sau khi gọi build_dot & describe_tables.
   - Truyền danh sách tables có tên bảng không tồn tại -> bỏ qua êm, không báo lỗi.
   - describe_tables trả về đúng số cột, PK/FK và số dòng.
2. DuckDB tạm KHÔNG khai báo FOREIGN KEY nào (1 fact + 3 dim):
   - build_dot tự động kích hoạt cơ chế suy ra theo tên cột, sinh đúng 3 mũi tên và kèm ghi chú "Quan hệ suy ra theo tên cột".
3. Kiểm tra lược đồ thật từ `warehouse/sql/01_schema.sql`: xác nhận đủ 6 khóa ngoại thật trong Star Schema + Prediction + Cluster.
"""

from __future__ import annotations

from pathlib import Path
import sys
import tempfile

import duckdb

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from warehouse.erd import build_dot, describe_tables, get_relations_info


def _assert_valid_dot(dot: str) -> None:
    assert dot.strip().startswith('digraph "DataWarehouseERD" {'), "DOT thiếu header digraph"
    assert dot.strip().endswith("}"), "DOT không đóng ngoặc nhọn"
    assert dot.count("<TABLE") == dot.count("</TABLE>"), "Thẻ HTML <TABLE> không cân bằng"
    assert "rankdir=LR;" in dot, "Thiếu rankdir=LR"


def test_real_fk_and_open_connection() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        db_file = Path(tmp) / "with_fk.duckdb"
        con = duckdb.connect(str(db_file))
        con.execute(
            """
            CREATE TABLE dim_customer (customer_id INTEGER PRIMARY KEY, full_name VARCHAR);
            CREATE TABLE dim_product (product_id INTEGER PRIMARY KEY, sku VARCHAR);
            CREATE TABLE dim_store (store_id INTEGER PRIMARY KEY, city VARCHAR);
            CREATE TABLE fact_sales (
                sale_id INTEGER PRIMARY KEY,
                customer_id INTEGER NOT NULL REFERENCES dim_customer(customer_id),
                product_id INTEGER NOT NULL REFERENCES dim_product(product_id),
                store_id INTEGER NOT NULL REFERENCES dim_store(store_id),
                amount DOUBLE
            );
            INSERT INTO dim_customer VALUES (1, 'An'), (2, 'Binh');
            INSERT INTO dim_product VALUES (10, 'P1');
            INSERT INTO dim_store VALUES (100, 'HCM');
            INSERT INTO fact_sales VALUES (1, 1, 10, 100, 99.5), (2, 2, 10, 100, 45.0);
            """
        )

        # 1a. Truyền kết nối ĐÃ MỞ -> không được đóng kết nối sau khi gọi
        dot = build_dot(con, tables=None, show_types=True)
        _assert_valid_dot(dot)
        assert dot.count(" -> ") == 3, f"Kỳ vọng 3 mũi tên FK thật, nhận được {dot.count(' -> ')}"
        assert "suy ra theo tên cột" not in dot.lower(), "Không được hiện ghi chú suy ra khi có FK thật"
        assert "#2A9D8F" in dot and "#E76F51" in dot, "Thiếu màu tiêu đề fact/dim"
        assert "🔑" in dot and "🔗" in dot, "Thiếu ký hiệu PK/FK"

        desc = describe_tables(con, tables=None)
        assert len(desc) > 0
        fact_rows = desc[desc["Bảng"] == "fact_sales"]
        assert int(fact_rows["Số dòng của bảng"].iloc[0]) == 2
        assert "PK" in fact_rows[fact_rows["Cột"] == "sale_id"]["Khóa"].iloc[0]
        assert "FK" in fact_rows[fact_rows["Cột"] == "customer_id"]["Khóa"].iloc[0]

        # Xác nhận kết nối truyền vào VẪN MỞ
        assert con.execute("SELECT 1").fetchone()[0] == 1, "Kết nối truyền vào đã bị đóng ngoài ý muốn!"

        # 1b. Truyền tables có tên không tồn tại -> không báo lỗi
        dot_partial = build_dot(con, tables=["fact_sales", "dim_customer", "bang_khong_ton_tai"])
        _assert_valid_dot(dot_partial)
        assert dot_partial.count(" -> ") == 1, "Chỉ nên có 1 mũi tên giữa fact_sales và dim_customer"
        assert "bang_khong_ton_tai" not in dot_partial

        con.close()

        # 1c. Truyền đường dẫn file (tự mở read_only=True và tự đóng)
        dot_from_path = build_dot(db_file)
        assert dot_from_path == dot
    print("[OK] Test 1 (FK thật + giữ mở kết nối + bỏ qua bảng không tồn tại) đạt 100%.")


def test_fallback_inferred_fk() -> None:
    with tempfile.TemporaryDirectory() as tmp:
        db_file = Path(tmp) / "no_fk.duckdb"
        con = duckdb.connect(str(db_file))
        con.execute(
            """
            CREATE TABLE dim_customer (customer_id INTEGER, full_name VARCHAR);
            CREATE TABLE dim_product (product_id INTEGER, sku VARCHAR);
            CREATE TABLE dim_store (store_id INTEGER, city VARCHAR);
            CREATE TABLE fact_sales (
                sale_id INTEGER,
                customer_id INTEGER,
                product_id INTEGER,
                store_id INTEGER,
                amount DOUBLE
            );
            """
        )
        con.close()

        rels, inferred = get_relations_info(db_file)
        assert inferred is True, "Phải kích hoạt cơ chế suy ra khi không có FK khai báo"
        assert len(rels) == 3, f"Kỳ vọng 3 quan hệ suy ra, nhận {len(rels)}"

        dot = build_dot(db_file, show_types=False)
        _assert_valid_dot(dot)
        assert dot.count(" -> ") == 3, f"Kỳ vọng 3 mũi tên suy ra, nhận {dot.count(' -> ')}"
        assert "suy ra theo tên cột" in dot.lower(), "Phải hiển thị ghi chú quan hệ suy ra theo tên cột"
    print("[OK] Test 2 (Cơ chế dự phòng suy ra theo tên cột khi không có FK) đạt 100%.")


def test_project_warehouse_schema() -> None:
    sql_path = PROJECT_ROOT / "warehouse" / "sql" / "01_schema.sql"
    sql = sql_path.read_text(encoding="utf-8")
    lines = [ln for ln in sql.splitlines() if not ln.strip().startswith("--")]
    stmts = [s.strip() for s in "\n".join(lines).split(";") if s.strip()]

    con = duckdb.connect(":memory:")
    for stmt in stmts:
        con.execute(stmt)

    # Kiểm tra Star Schema chính (4 bảng) -> 3 FK thật
    star_tables = ["fact_coupon_offer", "dim_user_profile", "dim_context", "dim_coupon"]
    rels_star, inferred_star = get_relations_info(con, tables=star_tables)
    assert inferred_star is False, "Star Schema thật phải dùng FK khai báo trong SQL"
    assert len(rels_star) == 3, f"Kỳ vọng 3 FK trong Star Schema chính, nhận {len(rels_star)}"

    # Kiểm tra mở rộng thêm fact_prediction + model_run + dm_cluster -> đủ 6 FK thật
    ext_tables = star_tables + ["fact_prediction", "model_run", "dm_cluster"]
    rels_ext, inferred_ext = get_relations_info(con, tables=ext_tables)
    assert inferred_ext is False
    assert len(rels_ext) == 6, f"Kỳ vọng 6 FK thật khi mở rộng, nhận {len(rels_ext)}"

    dot_ext = build_dot(con, tables=ext_tables)
    _assert_valid_dot(dot_ext)
    assert dot_ext.count(" -> ") == 6
    con.close()
    print("[OK] Test 3 (Lược đồ 01_schema.sql dự án: đủ 6 FK thật) đạt 100%.")


def main() -> None:
    test_real_fk_and_open_connection()
    test_fallback_inferred_fk()
    test_project_warehouse_schema()
    print("\n=== TẤT CẢ KIỂM THỬ ERD ĐẠT 100% ===")


if __name__ == "__main__":
    main()
