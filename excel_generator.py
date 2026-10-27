"""
Excel Generator for Database Schema Documentation
------------------------------------------------
Generates a formatted, publication-grade Excel workbook containing:
1. "Schema" sheet: Complete table column details, types, inferred purposes, and PK flags.
2. "Table Summary" sheet: High-level inventory of all tables, column counts, PK status, and business purpose.
"""

import openpyxl
from openpyxl.styles import Font, PatternFill, Alignment, Border, Side
from typing import Dict, List, Tuple


def build_schema_workbook(
    schema: Dict[str, List[Tuple[str, str, str, bool]]],
    table_purposes: Dict[str, str],
    output_path: str
) -> str:
    """
    Renders the schema dictionary and table purposes into an Excel workbook.
    
    :param schema: Dict[table_name -> list of (col_name, data_type, purpose, is_pk)]
    :param table_purposes: Dict[table_name -> purpose_text]
    :param output_path: Destination .xlsx file path
    :return: output_path
    """
    wb = openpyxl.Workbook()

    # ── Styling palette (matching specification) ─────────────────────────────
    HEADER_FILL = PatternFill("solid", fgColor="1D4E6B")   # dark teal
    TABLE_FILL  = PatternFill("solid", fgColor="D9EAF3")   # light blue stripe
    ALT_FILL    = PatternFill("solid", fgColor="EBF5FB")   # alternate row
    PK_FILL     = PatternFill("solid", fgColor="FFF3CD")   # light yellow for PK
    HEADER_FONT = Font(name="Arial", bold=True, color="FFFFFF", size=10)
    TITLE_FONT  = Font(name="Arial", bold=True, color="1D4E6B", size=10)
    BODY_FONT   = Font(name="Arial", size=9)
    WRAP        = Alignment(wrap_text=True, vertical="top")
    CENTER      = Alignment(horizontal="center", vertical="top")
    thin        = Side(style="thin", color="BBBBBB")
    BORDER      = Border(left=thin, right=thin, top=thin, bottom=thin)

    # ── Sheet 1: Schema ──────────────────────────────────────────────────────
    ws = wb.active
    ws.title = "Schema"

    headers = ["Table Name", "Column Name", "Data Type", "Purpose / Description", "PK"]
    for col_idx, h in enumerate(headers, 1):
        cell = ws.cell(row=1, column=col_idx, value=h)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = CENTER
        cell.border = BORDER

    row = 2
    table_list = sorted(schema.keys())

    for tbl in table_list:
        cols = schema[tbl]
        start_row = row

        if not cols:
            # Handle empty tables gracefully
            tbl_cell = ws.cell(row=row, column=1, value=tbl)
            tbl_cell.font = TITLE_FONT
            tbl_cell.fill = TABLE_FILL
            tbl_cell.alignment = Alignment(vertical="top", horizontal="left")
            tbl_cell.border = BORDER
            for c_idx in range(2, 6):
                empty_cell = ws.cell(row=row, column=c_idx, value="[No Columns]")
                empty_cell.font = BODY_FONT
                empty_cell.fill = TABLE_FILL
                empty_cell.border = BORDER
            row += 1
            continue

        for i, (col_name, dtype, purpose, is_pk) in enumerate(cols):
            fill = PK_FILL if is_pk else (TABLE_FILL if i % 2 == 0 else ALT_FILL)

            # Table name (only set on first row or for merge)
            tbl_cell = ws.cell(row=row, column=1, value=tbl if i == 0 else "")
            tbl_cell.font = TITLE_FONT if i == 0 else BODY_FONT
            tbl_cell.fill = fill
            tbl_cell.alignment = Alignment(vertical="top", horizontal="left")
            tbl_cell.border = BORDER

            # Column Name
            col_cell = ws.cell(row=row, column=2, value=col_name)
            col_cell.font = Font(name="Arial", size=9, bold=is_pk)
            col_cell.fill = fill
            col_cell.alignment = WRAP
            col_cell.border = BORDER

            # Data Type
            dt_cell = ws.cell(row=row, column=3, value=dtype)
            dt_cell.font = Font(name="Arial", size=9, color="444444")
            dt_cell.fill = fill
            dt_cell.alignment = WRAP
            dt_cell.border = BORDER

            # Purpose / Description
            pur_cell = ws.cell(row=row, column=4, value=purpose)
            pur_cell.font = BODY_FONT
            pur_cell.fill = fill
            pur_cell.alignment = WRAP
            pur_cell.border = BORDER

            # PK indicator
            pk_cell = ws.cell(row=row, column=5, value="✓" if is_pk else "")
            pk_cell.font = Font(name="Arial", size=9, bold=True, color="1D4E6B")
            pk_cell.fill = fill
            pk_cell.alignment = CENTER
            pk_cell.border = BORDER

            row += 1

        # Vertically merge table name cells across column 1 for the table's rows
        if len(cols) > 1:
            ws.merge_cells(start_row=start_row, start_column=1, end_row=row - 1, end_column=1)
            merged = ws.cell(row=start_row, column=1)
            merged.alignment = Alignment(vertical="top", horizontal="left", wrap_text=False)

    # Column widths & freeze pane
    ws.column_dimensions["A"].width = 32
    ws.column_dimensions["B"].width = 34
    ws.column_dimensions["C"].width = 22
    ws.column_dimensions["D"].width = 72
    ws.column_dimensions["E"].width = 5
    ws.freeze_panes = "A2"

    # ── Sheet 2: Table Summary ───────────────────────────────────────────────
    ws2 = wb.create_sheet("Table Summary")
    s_headers = ["#", "Table Name", "Column Count", "Has PK", "Purpose"]

    for col_idx, h in enumerate(s_headers, 1):
        cell = ws2.cell(row=1, column=col_idx, value=h)
        cell.font = HEADER_FONT
        cell.fill = HEADER_FILL
        cell.alignment = CENTER
        cell.border = BORDER

    for i, tbl in enumerate(table_list, 1):
        cols = schema[tbl]
        has_pk = any(c[3] for c in cols)
        fill = TABLE_FILL if i % 2 == 0 else ALT_FILL
        tbl_purpose = table_purposes.get(tbl, "")

        row_data = [i, tbl, len(cols), "Yes" if has_pk else "No", tbl_purpose]
        for col_idx, val in enumerate(row_data, 1):
            cell = ws2.cell(row=i + 1, column=col_idx, value=val)
            cell.font = BODY_FONT
            cell.fill = fill
            cell.alignment = WRAP if col_idx == 5 else (CENTER if col_idx in (1, 3, 4) else Alignment(vertical="top", horizontal="left"))
            cell.border = BORDER

    ws2.column_dimensions["A"].width = 5
    ws2.column_dimensions["B"].width = 36
    ws2.column_dimensions["C"].width = 14
    ws2.column_dimensions["D"].width = 8
    ws2.column_dimensions["E"].width = 65
    ws2.freeze_panes = "A2"

    # Save
    wb.save(output_path)
    return output_path
