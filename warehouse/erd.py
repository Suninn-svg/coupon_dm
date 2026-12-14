"""Tự động sinh sơ đồ ER (Graphviz DOT) và bảng mô tả lược đồ trực tiếp từ DuckDB Data Warehouse.

- Đọc danh sách bảng, cột và kiểu dữ liệu từ `information_schema.columns` theo `ordinal_position`.
- Đọc khóa chính (PRIMARY KEY) và khóa ngoại (FOREIGN KEY) thật từ `duckdb_constraints()`.
- Nếu cơ sở dữ liệu không khai báo khóa ngoại nào giữa các bảng được chọn, tự động suy ra
  theo quy ước tên (cột trong bảng `fact_*` trùng tên cột đầu tiên của bảng `dim_*`) và gắn
  ghi chú nhỏ "Quan hệ suy ra theo tên cột".
- Hỗ trợ truyền vào một kết nối DuckDB đang mở (KHÔNG đóng kết nối) hoặc đường dẫn file `.duckdb`
  (tự mở bằng `read_only=True` và đóng sạch sau khi xong).
"""

from __future__ import annotations

from contextlib import contextmanager
import html
from pathlib import Path
import re
from typing import Dict, Iterable, List, Optional, Sequence, Tuple, Union

import duckdb
import pandas as pd

SourceType = Union[duckdb.DuckDBPyConnection, str, Path]

FACT_COLOR = "#2A9D8F"
DIM_COLOR = "#E76F51"
OTHER_COLOR = "#6C757D"

_FK_REGEX = re.compile(
    r"FOREIGN\s+KEY\s*\(([^)]+)\)\s*REFERENCES\s+([^(]+?)\s*\(([^)]+)\)",
    flags=re.IGNORECASE,
)


def _quote_dot(name: str) -> str:
    """Thoát tên định danh an toàn trong chuỗi DOT bằng dấu nháy kép."""
    escaped = str(name).replace("\\", "\\\\").replace('"', '\\"')
    return f'"{escaped}"'


def _quote_sql_ident(name: str) -> str:
    """Thoát tên bảng/cột trong truy vấn SQL."""
    return '"' + str(name).replace('"', '""') + '"'


def _strip_sql_ident(raw: str) -> str:
    """Làm sạch tên bảng/cột trích từ constraint_text (bỏ schema prefix và dấu nháy)."""
    token = raw.strip()
    if "." in token:
        token = token.split(".")[-1]
    return token.strip().strip('"').strip("'").strip("`")


def _header_color(table_name: str) -> str:
    low = table_name.lower()
    if low.startswith("fact_"):
        return FACT_COLOR
    if low.startswith("dim_"):
        return DIM_COLOR
    return OTHER_COLOR


@contextmanager
def _open_connection(source: SourceType):
    """Dùng lại kết nối DuckDB đã mở (không đóng) hoặc tự mở read_only=True từ đường dẫn rồi đóng."""
    if isinstance(source, (str, Path)):
        db_path = Path(source)
        if not db_path.exists():
            raise FileNotFoundError(f"Không tìm thấy file DuckDB tại: {db_path}")
        conn = duckdb.connect(str(db_path), read_only=True)
        try:
            yield conn
        finally:
            conn.close()
    else:
        yield source


def list_tables(source: SourceType, schema: str = "main") -> List[str]:
    """Liệt kê tất cả các bảng thật (BASE TABLE) trong schema chỉ định."""
    with _open_connection(source) as conn:
        rows = conn.execute(
            """
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = ? AND table_type = 'BASE TABLE'
            ORDER BY table_name
            """,
            [schema],
        ).fetchall()
    return [str(r[0]) for r in rows]


def _resolve_tables(conn: duckdb.DuckDBPyConnection, tables: Optional[Sequence[str]], schema: str = "main") -> List[str]:
    existing = [
        str(r[0])
        for r in conn.execute(
            """
            SELECT table_name
            FROM information_schema.tables
            WHERE table_schema = ? AND table_type = 'BASE TABLE'
            ORDER BY table_name
            """,
            [schema],
        ).fetchall()
    ]
    existing_map = {t.lower(): t for t in existing}

    if tables is None:
        return [t for t in existing if t.lower().startswith(("fact_", "dim_"))]

    selected: List[str] = []
    seen = set()
    for name in tables:
        key = str(name).strip().lower()
        if key in existing_map and key not in seen:
            selected.append(existing_map[key])
            seen.add(key)
    return selected


def _read_metadata(
    conn: duckdb.DuckDBPyConnection,
    selected_tables: List[str],
    schema: str = "main",
) -> Tuple[
    Dict[str, List[Tuple[str, str]]],
    Dict[str, set],
    List[Tuple[str, str, str, str]],
    bool,
]:
    """Đọc cột/kiểu dữ liệu, PK thật, FK thật (hoặc suy ra theo tên cột nếu DB không khai báo FK)."""
    if not selected_tables:
        return {}, {}, [], False

    placeholders = ", ".join(["?"] * len(selected_tables))
    col_rows = conn.execute(
        f"""
        SELECT table_name, column_name, data_type
        FROM information_schema.columns
        WHERE table_schema = ? AND table_name IN ({placeholders})
        ORDER BY table_name, ordinal_position
        """,
        [schema, *selected_tables],
    ).fetchall()

    columns_by_table: Dict[str, List[Tuple[str, str]]] = {t: [] for t in selected_tables}
    for tname, cname, dtype in col_rows:
        columns_by_table[str(tname)].append((str(cname), str(dtype)))

    # Đọc PK & FK thật từ duckdb_constraints()
    c_rows = conn.execute(
        f"""
        SELECT table_name, constraint_type, constraint_text, constraint_column_names
        FROM duckdb_constraints()
        WHERE schema_name = ? AND table_name IN ({placeholders})
          AND constraint_type IN ('PRIMARY KEY', 'FOREIGN KEY')
        """,
        [schema, *selected_tables],
    ).fetchall()

    selected_lookup = {t.lower(): t for t in selected_tables}
    pks: Dict[str, set] = {t: set() for t in selected_tables}
    real_fks: List[Tuple[str, str, str, str]] = []
    seen_fk = set()

    for tname, ctype, ctext, col_names in c_rows:
        t_real = selected_lookup.get(str(tname).lower())
        if not t_real:
            continue
        if ctype == "PRIMARY KEY":
            if col_names:
                for cn in col_names:
                    pks[t_real].add(str(cn))
        elif ctype == "FOREIGN KEY" and ctext:
            m = _FK_REGEX.search(str(ctext))
            if not m:
                continue
            child_cols = [_strip_sql_ident(x) for x in m.group(1).split(",")]
            parent_tbl_raw = _strip_sql_ident(m.group(2))
            parent_cols = [_strip_sql_ident(x) for x in m.group(3).split(",")]
            parent_real = selected_lookup.get(parent_tbl_raw.lower())
            if not parent_real:
                continue
            # Khớp chính xác tên cột trong schema của bảng con và bảng cha
            child_col_map = {c.lower(): c for c, _ in columns_by_table[t_real]}
            parent_col_map = {c.lower(): c for c, _ in columns_by_table[parent_real]}
            for cc, pc in zip(child_cols, parent_cols):
                cc_real = child_col_map.get(cc.lower(), cc)
                pc_real = parent_col_map.get(pc.lower(), pc)
                edge = (t_real, cc_real, parent_real, pc_real)
                if edge not in seen_fk:
                    real_fks.append(edge)
                    seen_fk.add(edge)

    # Cơ chế dự phòng: nếu không có khóa ngoại nào được khai báo giữa các bảng đang vẽ,
    # suy ra theo quy ước tên (cột trong fact_* trùng tên cột đầu tiên của một bảng dim_*)
    inferred = False
    fks = list(real_fks)
    if len(real_fks) == 0:
        dim_first_col: Dict[str, Tuple[str, str]] = {}
        for t in selected_tables:
            if t.lower().startswith("dim_") and columns_by_table[t]:
                first_col = columns_by_table[t][0][0]
                dim_first_col[first_col.lower()] = (t, first_col)

        for t in selected_tables:
            if t.lower().startswith("fact_"):
                for cname, _ in columns_by_table[t]:
                    target = dim_first_col.get(cname.lower())
                    if target and target[0] != t:
                        edge = (t, cname, target[0], target[1])
                        if edge not in seen_fk:
                            fks.append(edge)
                            seen_fk.add(edge)
        if fks:
            inferred = True

    return columns_by_table, pks, fks, inferred


def get_relations_info(
    source: SourceType,
    tables: Optional[Sequence[str]] = None,
) -> Tuple[List[Tuple[str, str, str, str]], bool]:
    """Trả về danh sách quan hệ (child_tbl, child_col, parent_tbl, parent_col) và cờ inferred."""
    with _open_connection(source) as conn:
        selected = _resolve_tables(conn, tables)
        _, _, fks, inferred = _read_metadata(conn, selected)
    return fks, inferred


def build_dot(
    source: SourceType,
    tables: Optional[Sequence[str]] = None,
    show_types: bool = True,
) -> str:
    """Tạo chuỗi Graphviz DOT mô tả sơ đồ ER (kiểu Star Schema) từ cấu trúc thật trong DuckDB."""
    with _open_connection(source) as conn:
        selected = _resolve_tables(conn, tables)
        columns_by_table, pks, fks, inferred = _read_metadata(conn, selected)

    lines: List[str] = [
        'digraph "DataWarehouseERD" {',
        '  rankdir=LR;',
        '  graph [fontname="Arial", fontsize=11, pad="0.35", nodesep="0.50", ranksep="0.90", splines=true, bgcolor="transparent"];',
        '  node [shape=plain, fontname="Arial", fontsize=10];',
        '  edge [fontname="Arial", fontsize=9, color="#495057", arrowsize=0.80, penwidth=1.25];',
    ]

    if not selected:
        lines.append('  empty [shape=box, label="Không có bảng nào phù hợp để hiển thị"];')
        lines.append("}")
        return "\n".join(lines)

    if inferred:
        lines.append(
            '  labelloc="b"; labeljust="r"; '
            'label="Lưu ý: Quan hệ suy ra theo tên cột (CSDL không khai báo FOREIGN KEY)"; '
            'fontcolor="#6C757D";'
        )

    # Tập cột FK cho mỗi bảng để gắn biểu tượng 🔗
    fk_cols_by_table: Dict[str, set] = {t: set() for t in selected}
    for ct, cc, _, _ in fks:
        fk_cols_by_table[ct].add(cc)

    # Ánh xạ (table, col) -> mã PORT an toàn trong DOT
    port_map: Dict[Tuple[str, str], str] = {}

    # Sắp xếp để dim_ đứng hai bên, fact_ ở giữa
    dim_tables = [t for t in selected if t.lower().startswith("dim_")]
    fact_tables = [t for t in selected if t.lower().startswith("fact_")]
    other_tables = [t for t in selected if t not in dim_tables and t not in fact_tables]
    ordered_nodes = dim_tables + fact_tables + other_tables

    for tname in ordered_nodes:
        hdr_bg = _header_color(tname)
        cols = columns_by_table.get(tname, [])
        colspan = 2 if show_types else 1
        esc_tbl = html.escape(tname)

        tr_rows = [
            f'      <TR><TD COLSPAN="{colspan}" BGCOLOR="{hdr_bg}" ALIGN="LEFT" CELLPADDING="6">'
            f'<FONT COLOR="#FFFFFF"><B>{esc_tbl}</B></FONT></TD></TR>'
        ]
        for idx, (cname, dtype) in enumerate(cols):
            port_id = f"c{idx}"
            port_map[(tname, cname)] = port_id
            is_pk = cname in pks.get(tname, set())
            is_fk = cname in fk_cols_by_table.get(tname, set())

            if is_pk and is_fk:
                prefix = "🔑🔗 "
            elif is_pk:
                prefix = "🔑 "
            elif is_fk:
                prefix = "🔗 "
            else:
                prefix = "   "

            esc_col = html.escape(cname)
            col_display = f"<B>{esc_col}</B>" if is_pk else esc_col
            row_bg = "#FFFFFF" if idx % 2 == 0 else "#F8F9FA"

            if show_types:
                esc_type = html.escape(dtype)
                tr_rows.append(
                    f'      <TR>'
                    f'<TD PORT="{port_id}" ALIGN="LEFT" BGCOLOR="{row_bg}" CELLPADDING="4">{prefix}{col_display}</TD>'
                    f'<TD PORT="{port_id}_r" ALIGN="RIGHT" BGCOLOR="{row_bg}" CELLPADDING="4">'
                    f'<FONT COLOR="#6C757D" POINT-SIZE="9">{esc_type}</FONT></TD>'
                    f"</TR>"
                )
            else:
                tr_rows.append(
                    f'      <TR>'
                    f'<TD PORT="{port_id}" ALIGN="LEFT" BGCOLOR="{row_bg}" CELLPADDING="4">{prefix}{col_display}</TD>'
                    f"</TR>"
                )

        table_html = (
            '<\n'
            '    <TABLE BORDER="1" CELLBORDER="0" CELLSPACING="0" COLOR="#CBD2D9" BGCOLOR="#FFFFFF">\n'
            + "\n".join(tr_rows)
            + "\n    </TABLE>\n  >"
        )
        lines.append(f"  {_quote_dot(tname)} [label={table_html}];")

    # Đặt bảng fact nằm giữa các bảng dim khi có >= 2 bảng dim nối tới fact
    left_dims = set(dim_tables[: len(dim_tables) // 2]) if len(dim_tables) >= 2 and fact_tables else set()

    edge_style_extra = ', style="dashed"' if inferred else ""
    for ct, cc, pt, pc in fks:
        c_port = port_map.get((ct, cc))
        p_port = port_map.get((pt, pc))
        if not c_port or not p_port:
            continue

        c_left = f"{_quote_dot(ct)}:{_quote_dot(c_port)}"
        c_right = f"{_quote_dot(ct)}:{_quote_dot(c_port + '_r' if show_types else c_port)}"
        p_left = f"{_quote_dot(pt)}:{_quote_dot(p_port)}"
        p_right = f"{_quote_dot(pt)}:{_quote_dot(p_port + '_r' if show_types else p_port)}"

        if pt in left_dims and ct.lower().startswith("fact_"):
            # Đặt dim bên trái fact, nhưng dùng dir=back để mũi tên VẪN chỉ từ cột con (fact) sang cột cha (dim)
            lines.append(
                f'  {p_right} -> {c_left} [dir=back, arrowtail=normal, arrowhead=none, '
                f'tooltip="{html.escape(ct)}.{html.escape(cc)} → {html.escape(pt)}.{html.escape(pc)}"{edge_style_extra}];'
            )
        else:
            lines.append(
                f'  {c_right} -> {p_left} [arrowhead=normal, '
                f'tooltip="{html.escape(ct)}.{html.escape(cc)} → {html.escape(pt)}.{html.escape(pc)}"{edge_style_extra}];'
            )

    lines.append("}")
    return "\n".join(lines)


def describe_tables(
    source: SourceType,
    tables: Optional[Sequence[str]] = None,
) -> pd.DataFrame:
    """Trả về DataFrame mô tả chi tiết bảng, cột, kiểu dữ liệu, PK/FK, tham chiếu và số dòng."""
    with _open_connection(source) as conn:
        selected = _resolve_tables(conn, tables)
        columns_by_table, pks, fks, inferred = _read_metadata(conn, selected)

        fk_ref_map: Dict[Tuple[str, str], List[str]] = {}
        for ct, cc, pt, pc in fks:
            tag = f"{pt}.{pc}" + (" (suy ra)" if inferred else "")
            fk_ref_map.setdefault((ct, cc), []).append(tag)

        row_counts: Dict[str, int] = {}
        for t in selected:
            cnt = conn.execute(f"SELECT COUNT(*) FROM {_quote_sql_ident(t)}").fetchone()[0]
            row_counts[t] = int(cnt)

    records = []
    for t in selected:
        for cname, dtype in columns_by_table.get(t, []):
            is_pk = cname in pks.get(t, set())
            refs = fk_ref_map.get((t, cname), [])
            is_fk = len(refs) > 0
            key_parts = []
            if is_pk:
                key_parts.append("PK")
            if is_fk:
                key_parts.append("FK")
            records.append(
                {
                    "Bảng": t,
                    "Cột": cname,
                    "Kiểu dữ liệu": dtype,
                    "Khóa": ", ".join(key_parts),
                    "Tham chiếu": ", ".join(refs),
                    "Số dòng của bảng": row_counts[t],
                }
            )

    return pd.DataFrame(
        records,
        columns=["Bảng", "Cột", "Kiểu dữ liệu", "Khóa", "Tham chiếu", "Số dòng của bảng"],
    )
