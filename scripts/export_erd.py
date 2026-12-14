"""Xuất sơ đồ ER Star Schema từ DuckDB Data Warehouse ra `docs/star_schema.dot` (và PNG/SVG nếu có Graphviz `dot`).

Cách chạy:
    python scripts/export_erd.py
"""

from __future__ import annotations

from pathlib import Path
import shutil
import subprocess
import sys

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from warehouse.db import get_duckdb_path
from warehouse.erd import build_dot, get_relations_info

DEFAULT_STAR_TABLES = [
    "fact_coupon_offer",
    "dim_user_profile",
    "dim_context",
    "dim_coupon",
    "fact_prediction",
    "model_run",
]


def main() -> None:
    db_path = get_duckdb_path()
    if db_path is None or not db_path.exists():
        print(f"[LỖI] Không tìm thấy file DuckDB tại: {db_path}. Hãy chạy 12_build_warehouse.py trước.")
        sys.exit(1)

    docs_dir = PROJECT_ROOT / "docs"
    docs_dir.mkdir(parents=True, exist_ok=True)
    dot_path = docs_dir / "star_schema.dot"

    dot_code = build_dot(db_path, tables=DEFAULT_STAR_TABLES, show_types=True)
    rels, inferred = get_relations_info(db_path, tables=DEFAULT_STAR_TABLES)
    dot_path.write_text(dot_code, encoding="utf-8")

    print(f"[OK] Đã xuất mã DOT tại: {dot_path.relative_to(PROJECT_ROOT)}")
    print(
        f"     Số bảng: {len(DEFAULT_STAR_TABLES)} | Số quan hệ: {len(rels)} "
        f"({'suy ra theo tên cột' if inferred else 'khóa ngoại thật từ duckdb_constraints()'})"
    )

    dot_bin = shutil.which("dot")
    if dot_bin:
        for fmt in ("png", "svg"):
            out_img = docs_dir / f"star_schema.{fmt}"
            subprocess.run([dot_bin, f"-T{fmt}", str(dot_path), "-o", str(out_img)], check=True)
            print(f"[OK] Đã render {out_img.relative_to(PROJECT_ROOT)} bằng Graphviz CLI.")
    else:
        print(
            "[GHI CHÚ] Máy chưa cài lệnh `dot` (Graphviz CLI) nên chưa render PNG/SVG cục bộ.\n"
            "          App Streamlit vẫn hiển thị sơ đồ bình thường qua `st.graphviz_chart` phía trình duyệt.\n"
            "          Nếu muốn xuất PNG/SVG cho báo cáo: cài Graphviz (winget install Graphviz.Graphviz) "
            "rồi chạy lại `python scripts/export_erd.py`, hoặc dán `docs/star_schema.dot` vào https://dreampuf.github.io/GraphvizOnline/."
        )


if __name__ == "__main__":
    main()
