"""Tiện ích kết nối Data Warehouse dùng chung (DuckDB read-only mặc định & SQLAlchemy cho ETL/PostgreSQL).

Nguyên tắc quan trọng cho DuckDB:
- Trong cùng một tiến trình (vd: app Streamlit), KHÔNG mở nhiều kết nối khác chế độ (read_only vs read_write)
  tới cùng một file .duckdb.
- Mọi trang dashboard (kể cả Sơ đồ Data Warehouse) dùng chung một kết nối trả về từ `get_connection(read_only=True)`
  (bọc `@st.cache_resource` ở tầng app).
- Khi cần nâng cấp tính năng ghi dữ liệu sau này, chỉ cần truyền `read_only=False` vào `get_connection`.
"""

from __future__ import annotations

import os
from pathlib import Path
from typing import Optional

import duckdb
from sqlalchemy import create_engine, text
from sqlalchemy.engine import Engine

PROJECT_ROOT = Path(__file__).resolve().parent.parent
DEFAULT_DUCKDB_PATH = Path(__file__).resolve().parent / "coupon_dw.duckdb"


def get_duckdb_path(override_url: Optional[str] = None) -> Optional[Path]:
    """Xác định đường dẫn file .duckdb từ WAREHOUSE_URL hoặc mặc định `warehouse/coupon_dw.duckdb`.

    Trả về None nếu WAREHOUSE_URL trỏ tới hệ quản trị khác (vd: PostgreSQL).
    """
    url = override_url or os.environ.get("WAREHOUSE_URL")
    if not url:
        return DEFAULT_DUCKDB_PATH

    lower = url.strip().lower()
    if not lower.startswith("duckdb:///"):
        return None

    raw_path = url.strip()[len("duckdb:///") :]
    if raw_path == ":memory:":
        return None
    p = Path(raw_path)
    if not p.is_absolute():
        p = (PROJECT_ROOT / p).resolve()
    return p


def get_warehouse_url(override_url: Optional[str] = None) -> str:
    """Trả về chuỗi kết nối SQLAlchemy từ biến môi trường WAREHOUSE_URL hoặc mặc định DuckDB."""
    url = override_url or os.environ.get("WAREHOUSE_URL")
    if url:
        return url
    DEFAULT_DUCKDB_PATH.parent.mkdir(parents=True, exist_ok=True)
    return f"duckdb:///{DEFAULT_DUCKDB_PATH.resolve().as_posix()}"


def get_connection(
    read_only: bool = True,
    override_url: Optional[str] = None,
) -> duckdb.DuckDBPyConnection:
    """Mở kết nối DuckDB dùng chung (mặc định read_only=True để tránh khóa file và tương thích Streamlit Cloud)."""
    db_path = get_duckdb_path(override_url)
    if db_path is None:
        raise ValueError(
            "WAREHOUSE_URL hiện không trỏ tới file DuckDB cục bộ (ví dụ đang dùng PostgreSQL)."
        )
    if read_only and not db_path.exists():
        raise FileNotFoundError(
            f"Không tìm thấy file Data Warehouse DuckDB tại: {db_path}. "
            "Hãy chạy `python 12_build_warehouse.py` hoặc kiểm tra đường dẫn."
        )
    if not read_only:
        db_path.parent.mkdir(parents=True, exist_ok=True)
    return duckdb.connect(str(db_path), read_only=read_only)


def get_warehouse_engine(
    override_url: Optional[str] = None,
    read_only: bool = False,
) -> Engine:
    """Khởi tạo SQLAlchemy Engine (phục vụ ETL `12_build_warehouse.py` và hỗ trợ PostgreSQL)."""
    url = get_warehouse_url(override_url)
    if url.lower().startswith("duckdb:///") and read_only:
        return create_engine(url, connect_args={"read_only": True}, future=True)
    return create_engine(url, future=True)


def execute_sql_file(engine: Engine, sql_path: Path) -> None:
    """Đọc và thực thi lần lượt từng câu lệnh SQL chuẩn trong một file .sql."""
    raw_sql = sql_path.read_text(encoding="utf-8")
    lines = [ln for ln in raw_sql.splitlines() if not ln.strip().startswith("--")]
    cleaned = "\n".join(lines)
    statements = [stmt.strip() for stmt in cleaned.split(";") if stmt.strip()]

    with engine.begin() as conn:
        for stmt in statements:
            conn.execute(text(stmt))
