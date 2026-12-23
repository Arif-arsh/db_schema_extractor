"""
Database Schema Documentation Suite Generator
=============================================
Universal schema inspection and documentation suite for any database
(Oracle, SQL Server, PostgreSQL, MySQL, SQLite, MongoDB, etc.).

Exports in ONE GO:
1. Corporate Styled Excel Workbook (.xlsx) with Schema and Summary sheets
2. Interactive Dynamic HTML ER Visualizer (.html) with search & entity inspection
3. Complete Architecture Markdown Documentation (.md) with Mermaid ER diagrams
4. Standalone Mermaid ER Diagram (.mmd) for documentation and diagramming tools

All deliverables are automatically saved into a timestamped export directory!
"""

import os
import sys
import re
import argparse
import subprocess
import importlib.util
from datetime import datetime


def ensure_dependencies():
    """
    Automatically detects missing packages and installs them via pip before
    importing any project dependencies. Ensures zero-friction setup for new users.
    """
    CORE_PACKAGES = {
        "openpyxl": "openpyxl>=3.1.2",
        "sqlalchemy": "sqlalchemy>=2.0.0",
    }

    DB_DRIVERS = {
        "oracledb": "oracledb>=2.0.0",
        "pymssql": "pymssql>=2.2.0",
        "pyodbc": "pyodbc>=5.0.0",
        "pymongo": "pymongo>=4.6.0",
    }

    missing_core = [spec for mod, spec in CORE_PACKAGES.items() if importlib.util.find_spec(mod) is None]
    missing_drivers = [spec for mod, spec in DB_DRIVERS.items() if importlib.util.find_spec(mod) is None]

    if missing_core or missing_drivers:
        print("=" * 75)
        print("  AUTOMATIC SETUP: Detecting missing packages & installing dependencies...")
        print("  (This only runs once on your machine)")
        print("=" * 75)

        # 1. Install Core Libraries
        if missing_core:
            print(f"  Installing core libraries ({', '.join(missing_core)})...")
            try:
                subprocess.check_call(
                    [sys.executable, "-m", "pip", "install", *missing_core],
                    stdout=subprocess.DEVNULL
                )
                print("  ✓ Core libraries installed successfully.")
            except Exception as e:
                print(f"  [!] Failed to install core packages: {e}")
                print("  Please run: pip install -r requirements.txt")
                sys.exit(1)

        # 2. Install Database Drivers
        for spec in missing_drivers:
            mod_name = spec.split(">=")[0]
            print(f"  Installing driver: {mod_name}...", end=" ", flush=True)
            try:
                subprocess.check_call(
                    [sys.executable, "-m", "pip", "install", spec],
                    stdout=subprocess.DEVNULL,
                    stderr=subprocess.DEVNULL
                )
                print("✓")
            except Exception:
                print("(optional, skipped)")

        print("=" * 75)
        print("  ✓ All required dependencies are ready! Launching generator...\n")


# Run auto-installer before importing local modules
ensure_dependencies()

from db_inspector import extract_schema_from_connection_string
from semantic_learner import SchemaLearner
from excel_generator import build_schema_workbook
from html_generator import build_interactive_html
from markdown_generator import build_markdown_documentation
from interactive_wizard import run_interactive_wizard


def derive_db_name(conn_str: str, default_name: str = "Database") -> str:
    """Extracts a human-readable database or service name from connection string."""
    clean = conn_str.strip()
    # Check for Database= or Initial Catalog= in ADO.NET strings
    m = re.search(r'(?:Database|Initial Catalog)\s*=\s*([^;]+)', clean, re.IGNORECASE)
    if m:
        return m.group(1).strip()

    # Check for service_name or sid in Oracle
    m = re.search(r'service_name=([^&;\s]+)', clean, re.IGNORECASE)
    if m:
        return m.group(1).strip()
    m = re.search(r'sid=([^&;\s]+)', clean, re.IGNORECASE)
    if m:
        return m.group(1).strip()

    # Check for /database_name in URI
    m = re.search(r'/([a-zA-Z0-9_\-]+)(?:\?|$)', clean)
    if m and m.group(1).lower() not in ("localhost", "127.0.0.1"):
        return m.group(1).strip()

    # Check for SQLite file path
    if clean.endswith(".db") or clean.endswith(".sqlite"):
        base = os.path.splitext(os.path.basename(clean))[0]
        return base.replace("sqlite:///", "").strip()

    return default_name


def generate_full_schema_suite(
    connection_string: str,
    output_dir: str = None,
    schema_name: str = None,
    use_ai: bool = False,
    db_label: str = None
) -> dict:
    """
    Main execution function: extracts schema and generates all 4 deliverables in one go
    inside a timestamped folder.
    """
    print("=" * 75)
    print("  DATABASE SCHEMA & METADATA DOCUMENTATION SUITE")
    print("  All-in-One Automated Export (Excel + Interactive HTML + Markdown + Mermaid)")
    print("=" * 75)

    # 1. Determine Database Name & Create Timestamped Folder
    if not db_label:
        db_label = derive_db_name(connection_string, "Database_Schema")

    timestamp = datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
    folder_name = f"{db_label}_export_{timestamp}"

    if not output_dir:
        base_dir = os.path.dirname(os.path.abspath(__file__))
        output_dir = os.path.join(base_dir, "exports", folder_name)

    os.makedirs(output_dir, exist_ok=True)
    abs_out_dir = os.path.abspath(output_dir)

    # 2. Inspect Database Schema
    print(f"\n[1/4] Connecting to database and extracting live structure...")
    raw_schema = extract_schema_from_connection_string(connection_string, schema_name=schema_name)
    table_count = len(raw_schema)
    if table_count == 0:
        print("[!] No tables or collections found in the specified database/schema.")
        return {}

    total_cols = sum(len(tbl["columns"]) for tbl in raw_schema.values())
    print(f"      -> Discovered {table_count} tables/collections with {total_cols} total columns/fields.")

    # 3. Learn Semantics & Descriptions
    print(f"\n[2/4] Analyzing table and column semantics (learning descriptions)...")
    learner = SchemaLearner(use_ai=use_ai)
    processed_schema, table_purposes = learner.enrich_schema(raw_schema)

    # 4. Generate All 4 Deliverables in One Go
    print(f"\n[3/4] Exporting all deliverables into timestamped folder:")
    print(f"      Folder: {abs_out_dir}")

    # File paths
    excel_file = os.path.join(abs_out_dir, f"{db_label}_Schema_Reference.xlsx")
    html_file = os.path.join(abs_out_dir, f"{db_label}_Interactive_ER_Visualizer.html")
    md_file = os.path.join(abs_out_dir, f"{db_label}_Schema_Documentation.md")
    mmd_file = os.path.join(abs_out_dir, f"{db_label}_ER_Diagram.mmd")

    # (a) Excel
    print(f"      • Generating Excel Workbook (.xlsx)...")
    build_schema_workbook(processed_schema, table_purposes, excel_file)

    # (b) Interactive HTML ER Visualizer
    print(f"      • Generating Interactive HTML ER Visualizer (.html)...")
    build_interactive_html(processed_schema, table_purposes, html_file, db_name=db_label)

    # (c) Markdown Documentation with Mermaid
    print(f"      • Generating Markdown Architecture Documentation (.md)...")
    build_markdown_documentation(processed_schema, table_purposes, md_file, db_name=db_label)

    # (d) Standalone Mermaid file
    print(f"      • Extracting Standalone Mermaid ER Diagram (.mmd)...")
    with open(md_file, "r", encoding="utf-8") as f:
        content = f.read()
        if "```mermaid" in content:
            mermaid_part = content.split("```mermaid")[1].split("```")[0].strip()
            with open(mmd_file, "w", encoding="utf-8") as mf:
                mf.write(mermaid_part)

    print("\n" + "=" * 75)
    print("  ALL EXPORTS COMPLETED IN ONE GO!")
    print(f"  Target Folder : {abs_out_dir}")
    print(f"  Tables Found  : {table_count}")
    print(f"  Columns Total : {total_cols}")
    print("  Generated Files:")
    print(f"    1. Excel Workbook  : {os.path.basename(excel_file)}")
    print(f"    2. HTML Visualizer : {os.path.basename(html_file)}")
    print(f"    3. Markdown Docs   : {os.path.basename(md_file)}")
    print(f"    4. Mermaid Diagram : {os.path.basename(mmd_file)}")
    print("=" * 75)

    return {
        "folder": abs_out_dir,
        "excel": excel_file,
        "html": html_file,
        "markdown": md_file,
        "mermaid": mmd_file
    }


def main():
    parser = argparse.ArgumentParser(
        description="Extract and export database schema into Excel, Interactive HTML, and Markdown in one shot."
    )
    parser.add_argument(
        "--conn", "-c",
        dest="connection_string",
        type=str,
        default=None,
        help="Database connection string (Oracle, MSSQL, Postgres, MySQL, MongoDB, SQLite)"
    )
    parser.add_argument(
        "--out", "-o",
        dest="output_dir",
        type=str,
        default=None,
        help="Custom output directory (default: auto-creates exports/<db>_export_<timestamp>/)"
    )
    parser.add_argument(
        "--schema", "-s",
        dest="schema_name",
        type=str,
        default=None,
        help="Optional database schema name (e.g. dbo, HR, public)"
    )
    parser.add_argument(
        "--ai",
        action="store_true",
        help="Enable AI/LLM enhancement using GEMINI_API_KEY or OPENAI_API_KEY"
    )

    args = parser.parse_args()

    db_label = None

    if args.connection_string:
        conn = args.connection_string
        schema_name = args.schema_name
    else:
        conn, out_hint, schema_name = run_interactive_wizard()
        if out_hint and out_hint.endswith(".xlsx"):
            db_label = out_hint.replace("_Schema_Reference.xlsx", "").replace(".xlsx", "")

    if not conn:
        print("Error: No connection parameters provided.")
        sys.exit(1)

    output_dir = args.output_dir
    if output_dir:
        if output_dir.endswith(".xlsx") or output_dir.endswith(".xls"):
            file_base = os.path.splitext(os.path.basename(output_dir))[0]
            if not db_label:
                db_label = file_base.replace("_Schema_Reference", "").replace("_Schema", "")
            output_dir = None

    generate_full_schema_suite(
        connection_string=conn,
        output_dir=output_dir,
        schema_name=schema_name,
        use_ai=args.ai,
        db_label=db_label
    )


if __name__ == "__main__":
    main()
