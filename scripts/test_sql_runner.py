"""Kiểm thử tự động cho module warehouse/sql_runner.py (chế độ chỉ đọc 3 lớp)."""

from __future__ import annotations

from pathlib import Path
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from warehouse.db import get_connection
from warehouse.sql_runner import (
    SAMPLE_QUERIES,
    list_schema_catalog,
    run_readonly_query,
    validate_readonly_sql,
)


def test_validator_allows_safe_queries() -> None:
    valid_cases = [
        "SELECT 1;",
        "  -- comment\nSELECT * FROM dim_coupon; ",
        "/* block comment */ WITH cte AS (SELECT 1 AS a) SELECT * FROM cte",
        "SELECT 'DROP TABLE; DELETE FROM x' AS safe_literal",
        "DESCRIBE fact_coupon_offer",
        "SHOW TABLES",
        "SUMMARIZE dim_context",
    ]
    for q in valid_cases:
        cleaned = validate_readonly_sql(q)
        assert cleaned and not cleaned.endswith(";"), f"Expected clean SQL for: {q}"
    print("[PASS] 1/5 Validator cho phép đầy đủ truy vấn chỉ đọc hợp lệ (kể cả comment & chuỗi chứa từ khóa).")


def test_validator_blocks_unsafe_queries() -> None:
    blocked_cases = [
        "",
        "   -- only comment",
        "DELETE FROM fact_coupon_offer",
        "DROP TABLE dim_coupon",
        "UPDATE dim_coupon SET coupon = 'x'",
        "INSERT INTO dim_coupon VALUES (99, 'x', '1d')",
        "CREATE TABLE evil (a INT)",
        "ALTER TABLE dim_coupon ADD COLUMN x INT",
        "COPY fact_coupon_offer TO 'out.csv'",
        "ATTACH 'other.db' AS other",
        "PRAGMA version",
        "SET threads = 1",
        "SELECT 1; SELECT 2",
        "SELECT * FROM dim_coupon; DROP TABLE dim_coupon",
        "SELECT * FROM read_csv('C:/Windows/win.ini')",
        "SELECT * FROM read_parquet('foo.parquet')",
        "SELECT * FROM read_text('README.md')",
        "SELECT * FROM glob('*')",
    ]
    for q in blocked_cases:
        try:
            validate_readonly_sql(q)
        except ValueError:
            continue
        raise AssertionError(f"Validator FAILED to block unsafe SQL: {q!r}")
    print(f"[PASS] 2/5 Validator chặn thành công {len(blocked_cases)}/{len(blocked_cases)} câu lệnh ghi / đa lệnh / đọc tệp ngoài.")


def test_real_warehouse_sample_queries() -> None:
    conn = get_connection(read_only=True)
    try:
        for name, sql in SAMPLE_QUERIES.items():
            df, n_rows, truncated, elapsed_ms = run_readonly_query(conn, sql, max_rows=500)
            assert n_rows > 0, f"Sample query returned 0 rows: {name}"
            assert not truncated, f"Sample query unexpectedly truncated: {name}"
            assert elapsed_ms >= 0.0
            print(f"       - OK [{n_rows:2d} dòng, {elapsed_ms:5.1f} ms] {name}")

        # Kiểm tra kết nối gốc VẪN CÒN MỞ sau các truy vấn
        cnt = conn.execute("SELECT COUNT(*) FROM dim_context").fetchone()[0]
        assert cnt == 76, f"Expected dim_context=76, got {cnt}"
        print("[PASS] 3/5 Toàn bộ 6 câu truy vấn mẫu chạy đúng trên DuckDB thật và không đóng kết nối dùng chung.")
    finally:
        conn.close()


def test_row_limit_truncation() -> None:
    conn = get_connection(read_only=True)
    try:
        df, n_rows, truncated, _ = run_readonly_query(
            conn, "SELECT offer_id, accepted FROM fact_coupon_offer", max_rows=25
        )
        assert n_rows == 25 and len(df) == 25, f"Expected 25 rows, got {n_rows}"
        assert truncated is True, "Expected truncated=True for 12,610 rows with max_rows=25"
        print("[PASS] 4/5 Cơ chế giới hạn dòng (`max_rows=25`) cắt đúng 25 dòng và báo `truncated=True`.")
    finally:
        conn.close()


def test_schema_catalog() -> None:
    conn = get_connection(read_only=True)
    try:
        cat = list_schema_catalog(conn)
        names = set(cat["Tên bảng / View"].tolist())
        for expected in {"fact_coupon_offer", "dim_user_profile", "dim_context", "dim_coupon", "v_offer_wide", "v_calibration"}:
            assert expected in names, f"Missing {expected} in schema catalog"
        print(f"[PASS] 5/5 Danh mục lược đồ (`list_schema_catalog`) trả về đủ {len(cat)} bảng & View.")
    finally:
        conn.close()


def main() -> None:
    test_validator_allows_safe_queries()
    test_validator_blocks_unsafe_queries()
    test_real_warehouse_sample_queries()
    test_row_limit_truncation()
    test_schema_catalog()
    print("\n[HOÀN TẤT] 5/5 kiểm thử SQL Runner chỉ đọc đều ĐẠT!")


if __name__ == "__main__":
    main()
