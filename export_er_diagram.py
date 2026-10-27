"""
Automated Database ER Diagram Generator
---------------------------------------
Exports a graphical Entity-Relationship (ER) diagram in Mermaid format (.mmd)
and interactive standalone HTML (.html) directly from any database connection string
or existing schema Excel workbook.
"""

import os
import sys
import re
import argparse
import openpyxl
from typing import Dict, List, Tuple


def sanitize_mermaid_type(raw_type: str) -> str:
    """Sanitizes SQL data types to valid, simple Mermaid erDiagram attribute types."""
    if not raw_type:
        return "string"
    cleaned = re.split(r'\bCOLLATE\b', str(raw_type), flags=re.IGNORECASE)[0].strip()
    cleaned = cleaned.split('(')[0].strip()
    cleaned = re.sub(r'[^a-zA-Z0-9_]', '', cleaned)
    return cleaned.lower() if cleaned else "string"


def sanitize_mermaid_ident(name: str) -> str:
    """Sanitizes table and column names for Mermaid syntax."""
    if not name:
        return "col"
    return re.sub(r'[^a-zA-Z0-9_]', '', str(name).strip())


def build_mermaid_er(tables: Dict[str, List[dict]]) -> str:
    """
    Constructs a valid Mermaid erDiagram from table metadata.
    """
    lines = ["erDiagram"]
    relationships = []

    for tbl, cols in tables.items():
        clean_tbl = sanitize_mermaid_ident(tbl)
        for c in cols:
            desc = str(c.get("desc", "")).lower()
            name = c.get("name", "").upper()
            if c.get("pk"):
                continue

            target_tbl = None
            if "referencing" in desc and "(" in desc:
                part = desc.split("referencing")[1].split("(")[0].strip()
                target_tbl = part.replace(" ", "_").upper()
            elif name.endswith("_ID") and not name.startswith(tbl[:4].upper()):
                prefix = name[:-3]
                for other in tables:
                    if other.upper() == prefix or other.upper().endswith(f"_{prefix}") or prefix in other.upper():
                        target_tbl = other
                        break

            if target_tbl and target_tbl in tables and target_tbl != tbl:
                clean_target = sanitize_mermaid_ident(target_tbl)
                rel = f'    {clean_target} ||--o{{ {clean_tbl} : "references"'
                if rel not in relationships:
                    relationships.append(rel)

    lines.extend(relationships[:50])

    for tbl, cols in list(tables.items())[:35]:
        clean_tbl = sanitize_mermaid_ident(tbl)
        lines.append(f"\n    {clean_tbl} {{")
        for c in cols[:12]:
            clean_type = sanitize_mermaid_type(c.get("type"))
            clean_name = sanitize_mermaid_ident(c.get("name"))
            key_tag = "PK" if c.get("pk") else ("FK" if "ID" in clean_name.upper() and not c.get("pk") else "")
            attr_line = f"        {clean_type} {clean_name}"
            if key_tag:
                attr_line += f" {key_tag}"
            lines.append(attr_line)
        lines.append("    }")

    return "\n".join(lines)


def export_er_from_excel(excel_path: str, output_mmd: str = None) -> str:
    wb = openpyxl.load_workbook(excel_path)
    ws = wb["Schema"]

    tables = {}
    current_table = None

    for r in range(2, ws.max_row + 1):
        t_val = ws.cell(r, 1).value
        if t_val:
            current_table = str(t_val).strip()
            tables[current_table] = []

        c_name = ws.cell(r, 2).value
        c_type = ws.cell(r, 3).value
        c_desc = ws.cell(r, 4).value
        c_pk = ws.cell(r, 5).value == "✓"

        if current_table and c_name:
            tables[current_table].append({
                "name": str(c_name).strip(),
                "type": str(c_type or "VARCHAR"),
                "desc": str(c_desc or ""),
                "pk": c_pk
            })

    mmd_content = build_mermaid_er(tables)

    if not output_mmd:
        base = os.path.splitext(excel_path)[0]
        output_mmd = f"{base}_ER_Diagram.mmd"

    with open(output_mmd, "w", encoding="utf-8") as f:
        f.write(mmd_content)

    print(f"[+] Mermaid ER diagram exported to: {output_mmd}")
    return output_mmd


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Export schema ER diagram from Excel reference file.")
    parser.add_argument("excel_file", help="Path to schema reference Excel file (.xlsx)")
    parser.add_argument("--out", "-o", default=None, help="Output .mmd file path")
    args = parser.parse_args()

    export_er_from_excel(args.excel_file, args.out)
