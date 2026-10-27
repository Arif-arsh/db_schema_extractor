"""
Markdown Schema & Mermaid ER Documentation Generator
----------------------------------------------------
Dynamically generates complete Markdown documentation (.md) and Mermaid diagram (.mmd)
from extracted database schema metadata.
"""

import re
from typing import Dict, List, Tuple


def sanitize_mermaid_type(raw_type: str) -> str:
    """
    Sanitizes SQL data types to valid, simple Mermaid erDiagram attribute types.
    Strips out COLLATE clauses, lengths, precisions, quotes, brackets, and spaces.
    e.g. VARCHAR(max) COLLATE "SQL_Latin1_General_CP1_CI_AS" -> varchar
         DECIMAL(10, 2) -> decimal
         NUMBER(19) -> number
    """
    if not raw_type:
        return "string"

    # Strip COLLATE clause if present (e.g. VARCHAR COLLATE "SQL_Latin1...")
    cleaned = re.split(r'\bCOLLATE\b', str(raw_type), flags=re.IGNORECASE)[0].strip()
    # Strip parentheses/precision: VARCHAR(50) -> VARCHAR
    cleaned = cleaned.split('(')[0].strip()
    # Remove any quotes, brackets, spaces, or non-alphanumeric chars
    cleaned = re.sub(r'[^a-zA-Z0-9_]', '', cleaned)

    return cleaned.lower() if cleaned else "string"


def sanitize_mermaid_ident(name: str) -> str:
    """Sanitizes table and column names for Mermaid syntax."""
    if not name:
        return "col"
    return re.sub(r'[^a-zA-Z0-9_]', '', str(name).strip())


def build_markdown_documentation(
    processed_schema: Dict[str, List[Tuple[str, str, str, bool]]],
    table_purposes: Dict[str, str],
    output_md_path: str,
    db_name: str = "Database Schema"
) -> str:
    """
    Constructs a rich Markdown document with Mermaid ER diagram, subsystem architecture,
    and foreign key relationship matrix.
    """
    all_table_upper = {t.upper(): t for t in processed_schema.keys()}
    relationships = []
    matrix_rows = []

    # Detect relationships
    for tbl_name, cols in processed_schema.items():
        clean_tbl = sanitize_mermaid_ident(tbl_name)

        for col_name, dtype, purpose, is_pk in cols:
            col_upper = col_name.upper()
            target_tbl = None
            target_col = "ID"

            if "referencing" in purpose.lower() and "(" in purpose:
                try:
                    target_part = purpose.lower().split("referencing")[1].split("(")[0].strip()
                    cand = target_part.replace(" ", "_").upper()
                    if cand in all_table_upper:
                        target_tbl = all_table_upper[cand]
                    if "." in purpose:
                        target_col = purpose.split("(")[1].split(")")[0].split(".")[-1].strip()
                except Exception:
                    pass

            if not target_tbl and col_upper.endswith("_ID") and not is_pk:
                prefix = col_upper[:-3]
                for cand_u, orig_name in all_table_upper.items():
                    if cand_u == prefix or cand_u.startswith(prefix) or cand_u.endswith(f"_{prefix}") or prefix in cand_u:
                        if orig_name != tbl_name:
                            target_tbl = orig_name
                            target_col = col_name
                            break

            if target_tbl and target_tbl != tbl_name:
                clean_target = sanitize_mermaid_ident(target_tbl)
                rel = f'    {clean_target} ||--o{{ {clean_tbl} : "references"'
                if rel not in relationships:
                    relationships.append(rel)
                matrix_rows.append((tbl_name, col_name, target_tbl, target_col, "Many-to-One", purpose))

    # Construct Mermaid ER block
    mermaid_lines = ["erDiagram"]
    mermaid_lines.extend(relationships[:50])

    for tbl_name, cols in list(processed_schema.items())[:35]:
        clean_tbl = sanitize_mermaid_ident(tbl_name)
        mermaid_lines.append(f"\n    {clean_tbl} {{")
        for col_name, dtype, purpose, is_pk in cols[:12]:
            clean_type = sanitize_mermaid_type(dtype)
            clean_name = sanitize_mermaid_ident(col_name)
            key_tag = "PK" if is_pk else ("FK" if "ID" in col_name.upper() and not is_pk else "")
            attr_line = f"        {clean_type} {clean_name}"
            if key_tag:
                attr_line += f" {key_tag}"
            mermaid_lines.append(attr_line)
        mermaid_lines.append("    }")

    mermaid_block = "\n".join(mermaid_lines)

    # Markdown template
    md_content = f"""# {db_name} — Database Schema & Architecture Reference

> [!NOTE]
> This documentation was generated automatically. It details the structural relationships, foreign keys, entity responsibilities, and visual ER diagrams for **{db_name}**.

---

## 1. Visual Entity-Relationship (ER) Diagram

```mermaid
{mermaid_block}
```

---

## 2. Foreign Key Relational Reference Matrix

The following table catalogs all foreign key dependencies and relational pathways across entities:

| Source Table (Child) | Foreign Key Column | Target Table (Parent) | Target Key | Rel Type | Description / Purpose |
| :--- | :--- | :--- | :--- | :--- | :--- |
"""

    if matrix_rows:
        for src, col, tgt, tcol, rtype, purp in matrix_rows:
            clean_purp = purp.replace("|", "/")
            md_content += f"| `{src}` | `{col}` | `{tgt}` | `{tcol}` | {rtype} | {clean_purp} |\n"
    else:
        md_content += "| *N/A* | *No explicit foreign keys detected* | *N/A* | *N/A* | *N/A* | *Isolated entities* |\n"

    md_content += """
---

## 3. Entity Inventory & Responsibilities

| # | Table Name | Columns | Has PK | Business Purpose / Responsibility |
| :---: | :--- | :---: | :---: | :--- |
"""
    for idx, (tbl_name, cols) in enumerate(processed_schema.items(), 1):
        has_pk = "Yes" if any(c[3] for c in cols) else "No"
        desc = table_purposes.get(tbl_name, "").replace("|", "/")
        md_content += f"| {idx} | **`{tbl_name}`** | {len(cols)} | {has_pk} | {desc} |\n"

    with open(output_md_path, "w", encoding="utf-8") as f:
        f.write(md_content)

    return output_md_path
