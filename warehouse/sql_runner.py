"""Thực thi truy vấn SQL chỉ đọc (read-only) an toàn trên Data Warehouse (DuckDB / SQLAlchemy).

Thiết kế an toàn 3 lớp:
1. Dùng chung kết nối DuckDB đã mở `read_only=True` thông qua cursor cục bộ (`conn.cursor()`),
   không mở kết nối mới và không bao giờ đóng kết nối gốc.
2. Kiểm định câu lệnh trước khi chạy (`validate_readonly_sql`):
   - Chỉ cho phép 1 câu lệnh duy nhất bắt đầu bằng SELECT / WITH / SHOW / DESCRIBE / DESC / EXPLAIN / SUMMARIZE.
   - Chặn nhiều câu lệnh nối nhau bởi dấu `;` ngoài chuỗi ký tự.
   - Chặn toàn bộ từ khóa DDL/DML/quản trị (INSERT, UPDATE, DELETE, DROP, ALTER, CREATE, COPY, ATTACH, PRAGMA, SET...).
   - Chặn các hàm đọc tệp/mạng ngoài của DuckDB (read_csv*, read_parquet*, read_json*, read_text, glob...).
3. Giới hạn số dòng nạp về bộ nhớ bằng `fetchmany(max_rows + 1)` để tránh treo trình duyệt.
"""

from __future__ import annotations

import re
import time
from typing import Any

import duckdb
import pandas as pd
from sqlalchemy import text
from sqlalchemy.engine import Engine

ALLOWED_START_KEYWORDS = {
    "SELECT",
    "WITH",
    "SHOW",
    "DESCRIBE",
    "DESC",
    "EXPLAIN",
    "SUMMARIZE",
}

FORBIDDEN_KEYWORDS = {
    "INSERT",
    "UPDATE",
    "DELETE",
    "DROP",
    "ALTER",
    "CREATE",
    "TRUNCATE",
    "REPLACE",
    "MERGE",
    "ATTACH",
    "DETACH",
    "PRAGMA",
    "SET",
    "RESET",
    "LOAD",
    "INSTALL",
    "COPY",
    "EXPORT",
    "IMPORT",
    "CALL",
    "VACUUM",
    "CHECKPOINT",
    "GRANT",
    "REVOKE",
    "BEGIN",
    "COMMIT",
    "ROLLBACK",
    "FORCE",
    "PIVOT_WIDER",
}

FORBIDDEN_EXTERNAL_FUNCTIONS = {
    "read_csv",
    "read_csv_auto",
    "read_parquet",
    "read_json",
    "read_json_auto",
    "read_ndjson",
    "read_ndjson_auto",
    "read_ndjson_objects",
    "read_text",
    "read_blob",
    "read_xlsx",
    "sniff_csv",
    "glob",
    "parquet_scan",
    "parquet_metadata",
    "parquet_schema",
    "sqlite_scan",
    "sqlite_attach",
    "postgres_scan",
    "postgres_attach",
    "mysql_scan",
    "http_get",
    "duckdb_secrets",
    "duckdb_extensions",
    "duckdb_settings",
}

SAMPLE_QUERIES: dict[str, str] = {
    "1. Tỷ lệ chấp nhận theo loại Coupon & Thời hạn": """SELECT
    coupon,
    expiration,
    COUNT(*) AS so_luot,
    ROUND(AVG(CAST(accepted AS DOUBLE)) * 100, 2) AS ty_le_chap_nhan_pct,
    ROUND(AVG(proba) * 100, 2) AS xac_suat_du_doan_tb_pct
FROM v_offer_wide
GROUP BY coupon, expiration
ORDER BY ty_le_chap_nhan_pct DESC;""",
    "2. Top 10 nghề nghiệp có tỷ lệ chấp nhận cao nhất": """SELECT
    u.occupation AS nghe_nghiep,
    COUNT(*) AS so_luot,
    COUNT(DISTINCT u.profile_id) AS so_ho_so,
    ROUND(AVG(CAST(f.accepted AS DOUBLE)) * 100, 2) AS ty_le_chap_nhan_pct
FROM fact_coupon_offer AS f
INNER JOIN dim_user_profile AS u ON f.profile_id = u.profile_id
GROUP BY u.occupation
HAVING COUNT(*) >= 100
ORDER BY ty_le_chap_nhan_pct DESC
LIMIT 10;""",
    "3. Thống kê chấp nhận & dự đoán OOF theo 3 cụm K-Means": """SELECT
    cl.cluster_id AS cum,
    COUNT(*) AS so_luot,
    ROUND(AVG(CAST(f.accepted AS DOUBLE)) * 100, 2) AS chap_nhan_thuc_te_pct,
    ROUND(AVG(p.proba) * 100, 2) AS xac_suat_oof_tb_pct,
    ROUND(AVG(CAST(u.has_children AS DOUBLE)) * 100, 1) AS ty_le_co_con_pct
FROM fact_coupon_offer AS f
INNER JOIN dm_cluster AS cl ON f.offer_id = cl.offer_id
INNER JOIN dim_user_profile AS u ON f.profile_id = u.profile_id
LEFT JOIN fact_prediction AS p ON f.offer_id = p.offer_id
GROUP BY cl.cluster_id
ORDER BY chap_nhan_thuc_te_pct DESC;""",
    "4. Đối chiếu hiệu quả dự đoán Out-of-Fold theo từng Fold": """SELECT
    p.fold,
    COUNT(*) AS so_mau,
    COUNT(DISTINCT f.profile_id) AS so_ho_so_khach,
    ROUND(AVG(CAST(f.accepted AS DOUBLE)) * 100, 2) AS thuc_te_y1_pct,
    ROUND(AVG(CAST(CASE WHEN p.pred_at_0_50 = f.accepted THEN 1 ELSE 0 END AS DOUBLE)) * 100, 2) AS accuracy_050_pct,
    ROUND(AVG(p.proba) * 100, 2) AS proba_tb_pct
FROM fact_prediction AS p
INNER JOIN fact_coupon_offer AS f ON p.offer_id = f.offer_id
GROUP BY p.fold
ORDER BY p.fold;""",
    "5. Top 15 luật kết hợp dẫn đến chấp nhận (Y=1)": """SELECT
    antecedents,
    consequents,
    ROUND(support * 100, 2) AS support_pct,
    ROUND(confidence * 100, 2) AS confidence_pct,
    ROUND(lift, 4) AS lift
FROM dm_rules
WHERE rule_target = 'Y=1' AND confidence >= 0.70 AND lift > 1.2
ORDER BY lift DESC, confidence DESC
LIMIT 15;""",
    "6. Kiểm tra bảng hiệu chuẩn xác suất (v_calibration)": """SELECT
    proba_bin AS khoang_xac_suat,
    n_offers AS so_luot,
    ROUND(avg_predicted_proba * 100, 2) AS du_doan_tb_pct,
    ROUND(actual_accept_rate * 100, 2) AS thuc_te_pct,
    ROUND(calibration_gap * 100, 2) AS chenh_lech_pct
FROM v_calibration
ORDER BY bin_idx;""",
}


def _strip_comments_and_strings(sql: str) -> str:
    """Loại bỏ comment SQL (-- và /* */) và thay nội dung chuỗi nháy đơn/kép bằng khoảng trắng để kiểm tra từ khóa an toàn."""
    out: list[str] = []
    i = 0
    n = len(sql)
    while i < n:
        ch = sql[i]
        # Line comment -- ...
        if ch == "-" and i + 1 < n and sql[i + 1] == "-":
            i += 2
            while i < n and sql[i] != "\n":
                i += 1
            out.append(" ")
            continue
        # Block comment /* ... */
        if ch == "/" and i + 1 < n and sql[i + 1] == "*":
            i += 2
            while i + 1 < n and not (sql[i] == "*" and sql[i + 1] == "/"):
                i += 1
            i = min(n, i + 2)
            out.append(" ")
            continue
        # Single-quoted string literal '...' (handles '' escape)
        if ch == "'":
            i += 1
            while i < n:
                if sql[i] == "'":
                    if i + 1 < n and sql[i + 1] == "'":
                        i += 2
                        continue
                    i += 1
                    break
                i += 1
            out.append(" '' ")
            continue
        # Double-quoted identifier "..." (keep identifier name? replace safely so quotes don't hide keywords)
        if ch == '"':
            i += 1
            while i < n:
                if sql[i] == '"':
                    if i + 1 < n and sql[i + 1] == '"':
                        i += 2
                        continue
                    i += 1
                    break
                i += 1
            out.append(" \"\" ")
            continue
        out.append(ch)
        i += 1
    return "".join(out)


def validate_readonly_sql(sql: str) -> str:
    """Kiểm tra câu lệnh SQL chỉ đọc hợp lệ; trả về câu lệnh đã bỏ dấu `;` cuối hoặc ném ValueError rõ ràng."""
    if not sql or not sql.strip():
        raise ValueError("Câu lệnh SQL đang trống. Hãy nhập một truy vấn `SELECT ...`.")

    sanitized = _strip_comments_and_strings(sql).strip()
    if not sanitized:
        raise ValueError("Câu lệnh SQL chỉ chứa chú thích hoặc khoảng trắng.")

    # Cho phép tối đa một dấu `;` ở cuối câu lệnh; cấm nối nhiều câu lệnh
    sanitized_no_trailing = sanitized.rstrip(";").strip()
    if ";" in sanitized_no_trailing:
        raise ValueError("Chỉ cho phép thực thi một câu lệnh SQL duy nhất mỗi lần (không nối nhiều lệnh bằng dấu `;`).")

    tokens = re.findall(r"[A-Za-z_][A-Za-z0-9_]*", sanitized_no_trailing)
    if not tokens:
        raise ValueError("Không nhận diện được từ khóa SQL hợp lệ.")

    first_kw = tokens[0].upper()
    if first_kw not in ALLOWED_START_KEYWORDS:
        allowed_str = ", ".join(sorted(ALLOWED_START_KEYWORDS))
        raise ValueError(
            f"Chỉ cho phép truy vấn chỉ đọc bắt đầu bằng: {allowed_str}. "
            f"(Đang phát hiện từ khóa đầu: `{first_kw}`)."
        )

    for tok in tokens:
        up = tok.upper()
        if up in FORBIDDEN_KEYWORDS:
            raise ValueError(f"Từ khóa `{up}` không được phép trong chế độ truy vấn chỉ đọc.")
        low = tok.lower()
        if low in FORBIDDEN_EXTERNAL_FUNCTIONS:
            raise ValueError(
                f"Hàm đọc tệp/tài nguyên ngoài `{tok}` bị chặn vì lý do bảo mật; "
                "chỉ được truy vấn các bảng và View trong Data Warehouse."
            )

    # Làm sạch dấu `;` cuối trên câu lệnh gốc để chạy sạch trên cả DuckDB & SQLAlchemy
    cleaned_original = sql.strip()
    while cleaned_original.endswith(";"):
        cleaned_original = cleaned_original[:-1].rstrip()
    return cleaned_original


def run_readonly_query(
    source: duckdb.DuckDBPyConnection | Engine,
    sql: str,
    max_rows: int = 500,
) -> tuple[pd.DataFrame, int, bool, float]:
    """Thực thi truy vấn SQL chỉ đọc và trả về (df, row_count, truncated, elapsed_ms).

    - Không bao giờ đóng kết nối `source` được truyền vào.
    - Trên DuckDB, tạo cursor cục bộ (`source.cursor()`) để an toàn luồng và đóng cursor sau khi xong.
    """
    if max_rows < 1:
        raise ValueError("Giới hạn số dòng (`max_rows`) phải >= 1.")

    cleaned_sql = validate_readonly_sql(sql)
    t0 = time.perf_counter()

    if isinstance(source, duckdb.DuckDBPyConnection):
        cur = source.cursor()
        try:
            cur.execute(cleaned_sql)
            desc = cur.description or []
            columns = [col[0] for col in desc]
            rows = cur.fetchmany(max_rows + 1)
        finally:
            cur.close()
    elif isinstance(source, Engine):
        with source.connect() as conn:
            res = conn.execute(text(cleaned_sql))
            columns = list(res.keys())
            rows = res.fetchmany(max_rows + 1)
    else:
        raise TypeError("`source` phải là kết nối DuckDBPyConnection hoặc SQLAlchemy Engine.")

    elapsed_ms = (time.perf_counter() - t0) * 1000.0
    truncated = len(rows) > max_rows
    if truncated:
        rows = rows[:max_rows]

    df = pd.DataFrame(rows, columns=columns)
    return df, len(df), truncated, elapsed_ms


def list_schema_catalog(source: duckdb.DuckDBPyConnection | Engine) -> pd.DataFrame:
    """Liệt kê toàn bộ bảng và View trong schema `main` kèm danh sách cột để tra cứu nhanh khi viết SQL."""
    catalog_sql = """
        SELECT
            t.table_type,
            t.table_name,
            c.column_name,
            c.data_type,
            c.ordinal_position
        FROM information_schema.tables AS t
        INNER JOIN information_schema.columns AS c
            ON t.table_schema = c.table_schema AND t.table_name = c.table_name
        WHERE t.table_schema = 'main'
        ORDER BY
            CASE WHEN t.table_type = 'VIEW' THEN 1 ELSE 0 END,
            t.table_name,
            c.ordinal_position
    """
    df_raw, _, _, _ = run_readonly_query(source, catalog_sql, max_rows=2000)
    if df_raw.empty:
        return pd.DataFrame(columns=["Loại", "Tên bảng / View", "Số cột", "Danh sách cột (kiểu)"])

    records = []
    for (ttype, tname), grp in df_raw.groupby(["table_type", "table_name"], sort=False):
        cols_fmt = ", ".join(f"{r['column_name']} ({r['data_type']})" for _, r in grp.iterrows())
        records.append(
            {
                "Loại": "View" if str(ttype).upper() == "VIEW" else "Table",
                "Tên bảng / View": tname,
                "Số cột": len(grp),
                "Danh sách cột (kiểu)": cols_fmt,
            }
        )
    return pd.DataFrame(records)
