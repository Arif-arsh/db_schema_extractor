"""
Interactive Database Connection Wizard
--------------------------------------
Prompts users step-by-step for database parameters (Database Type, Server Name,
Port, Database Name, User ID, Password, etc.) so any user can generate schema
documentation without needing to construct complex connection URIs manually.
"""

import os
import sys
import getpass
import urllib.parse
from typing import Tuple, Optional


def ask_input(prompt: str, default: Optional[str] = None, hide_input: bool = False) -> str:
    """
    Prompt user for input with optional default value and optional password masking.
    """
    display_prompt = prompt
    if default:
        display_prompt += f" [{default}]"
    display_prompt += ": "

    if hide_input:
        val = getpass.getpass(display_prompt)
        if not val and default is not None:
            return default
        return val.strip()
    else:
        val = input(display_prompt).strip()
        if not val and default is not None:
            return default
        return val


def run_interactive_wizard() -> Tuple[str, str, Optional[str]]:
    """
    Interactive terminal wizard that asks questions step-by-step.
    Returns: (connection_string, output_excel_path, schema_name)
    """
    print("=" * 72)
    print(" DATABASE SCHEMA & METADATA DOCUMENTATION GENERATOR")
    print(" Interactive Connection Wizard")
    print("=" * 72)
    print("\nSelect your Database:")
    print("  [1] Microsoft SQL Server (MSSQL)")
    print("  [2] Oracle Database")
    print("  [3] PostgreSQL")
    print("  [4] MySQL / MariaDB")
    print("  [5] MongoDB")
    print("  [6] SQLite")
    print("  [7] Paste Full Connection String (URI / .NET XML / JSON config)")
    print("  [0] Exit")

    choice = ask_input("\nEnter choice [1-7]", default="1").lower()

    if choice in ("0", "exit", "quit", "q"):
        print("Cancelled.")
        sys.exit(0)

    # ── 1. SQL SERVER ────────────────────────────────────────────────────────
    if choice in ("1", "mssql", "sql", "sqlserver"):
        print("\n--- Microsoft SQL Server Configuration ---")
        host = ask_input("Server Name / Instance (e.g. localhost, .\\SQLEXPRESS, or 192.168.1.10)", default="localhost")
        db_name = ask_input("Database Name")
        while not db_name:
            print("  [!] Database Name cannot be empty.")
            db_name = ask_input("Database Name")

        print("\nAuthentication Method:")
        print("  [1] Windows Authentication (Trusted / Local Windows Account - No password required)")
        print("  [2] SQL Server Authentication (Username & Password - e.g. sa)")
        auth_choice = ask_input("Select Authentication [1/2]", default="1").strip()

        from db_inspector import get_best_sqlserver_odbc_driver

        if auth_choice == "1":
            driver = urllib.parse.quote_plus(get_best_sqlserver_odbc_driver())
            conn_str = f"mssql+pyodbc://@{host}/{db_name}?driver={driver}&trusted_connection=yes&TrustServerCertificate=yes"
        else:
            user = ask_input("User ID / Username", default="sa")
            pwd = ask_input("Password", hide_input=True)
            encoded_pwd = urllib.parse.quote_plus(pwd)
            encoded_user = urllib.parse.quote_plus(user)

            if "\\" in host:
                driver = urllib.parse.quote_plus(get_best_sqlserver_odbc_driver())
                conn_str = f"mssql+pyodbc://{encoded_user}:{encoded_pwd}@{host}/{db_name}?driver={driver}&TrustServerCertificate=yes"
            else:
                port = ask_input("Port", default="1433")
                conn_str = f"mssql+pymssql://{encoded_user}:{encoded_pwd}@{host}:{port}/{db_name}"

        default_out = f"{db_name}_Schema_Reference.xlsx"
        out_excel = ask_input("Output Excel file name", default=default_out)
        return conn_str, out_excel, None

    # ── 2. ORACLE DATABASE ───────────────────────────────────────────────────
    elif choice in ("2", "oracle"):
        print("\n--- Oracle Database Configuration ---")
        host = ask_input("Host / IP Address", default="localhost")
        port = ask_input("Port", default="1521")
        conn_type = ask_input("Connect by: [1] Service Name, [2] SID", default="1")
        if conn_type.strip() == "2":
            sid = ask_input("Oracle SID", default="XE")
            svc_param = f"sid={sid}"
            default_out = f"{sid}_Oracle_Schema.xlsx"
        else:
            svc_name = ask_input("Oracle Service Name", default="ORCLPDB1")
            svc_param = f"service_name={svc_name}"
            default_out = f"{svc_name}_Oracle_Schema.xlsx"

        user = ask_input("User ID / Schema Name")
        while not user:
            print("  [!] User ID / Schema cannot be empty.")
            user = ask_input("User ID / Schema Name")

        pwd = ask_input("Password", hide_input=True)

        encoded_pwd = urllib.parse.quote_plus(pwd)
        encoded_user = urllib.parse.quote_plus(user)

        conn_str = f"oracle+oracledb://{encoded_user}:{encoded_pwd}@{host}:{port}/?{svc_param}"
        out_excel = ask_input("Output Excel file name", default=default_out)
        return conn_str, out_excel, None

    # ── 3. POSTGRESQL ────────────────────────────────────────────────────────
    elif choice in ("3", "postgres", "postgresql", "pg"):
        print("\n--- PostgreSQL Configuration ---")
        host = ask_input("Host / IP Address", default="localhost")
        port = ask_input("Port", default="5432")
        db_name = ask_input("Database Name")
        while not db_name:
            print("  [!] Database Name cannot be empty.")
            db_name = ask_input("Database Name")

        user = ask_input("Username", default="postgres")
        pwd = ask_input("Password", hide_input=True)
        schema_name = ask_input("Schema Name", default="public")

        encoded_pwd = urllib.parse.quote_plus(pwd)
        encoded_user = urllib.parse.quote_plus(user)

        conn_str = f"postgresql://{encoded_user}:{encoded_pwd}@{host}:{port}/{db_name}"
        default_out = f"{db_name}_Schema_Reference.xlsx"
        out_excel = ask_input("Output Excel file name", default=default_out)
        return conn_str, out_excel, schema_name

    # ── 4. MYSQL / MARIADB ───────────────────────────────────────────────────
    elif choice in ("4", "mysql", "mariadb"):
        print("\n--- MySQL / MariaDB Configuration ---")
        host = ask_input("Host / IP Address", default="localhost")
        port = ask_input("Port", default="3306")
        db_name = ask_input("Database Name")
        while not db_name:
            print("  [!] Database Name cannot be empty.")
            db_name = ask_input("Database Name")

        user = ask_input("Username", default="root")
        pwd = ask_input("Password", hide_input=True)

        encoded_pwd = urllib.parse.quote_plus(pwd)
        encoded_user = urllib.parse.quote_plus(user)

        conn_str = f"mysql+pymysql://{encoded_user}:{encoded_pwd}@{host}:{port}/{db_name}"
        default_out = f"{db_name}_Schema_Reference.xlsx"
        out_excel = ask_input("Output Excel file name", default=default_out)
        return conn_str, out_excel, None

    # ── 5. MONGODB ───────────────────────────────────────────────────────────
    elif choice in ("5", "mongo", "mongodb"):
        print("\n--- MongoDB Configuration ---")
        m_mode = ask_input("Connection Method: [1] Standard Host/Port, [2] Atlas Connection URI", default="1")
        if m_mode.strip() == "2":
            uri = ask_input("MongoDB Connection URI (mongodb+srv://...)")
            default_out = "MongoDB_Schema_Reference.xlsx"
            out_excel = ask_input("Output Excel file name", default=default_out)
            return uri, out_excel, None
        else:
            host = ask_input("Host / IP Address", default="localhost")
            port = ask_input("Port", default="27017")
            db_name = ask_input("Database Name")
            while not db_name:
                print("  [!] Database Name cannot be empty.")
                db_name = ask_input("Database Name")

            user = ask_input("Username (press Enter if none)", default="")
            if user:
                pwd = ask_input("Password", hide_input=True)
                encoded_pwd = urllib.parse.quote_plus(pwd)
                encoded_user = urllib.parse.quote_plus(user)
                conn_str = f"mongodb://{encoded_user}:{encoded_pwd}@{host}:{port}/{db_name}"
            else:
                conn_str = f"mongodb://{host}:{port}/{db_name}"

            default_out = f"{db_name}_Mongo_Schema.xlsx"
            out_excel = ask_input("Output Excel file name", default=default_out)
            return conn_str, out_excel, None

    # ── 6. SQLITE ────────────────────────────────────────────────────────────
    elif choice in ("6", "sqlite"):
        print("\n--- SQLite Configuration ---")
        db_path = ask_input("Path to SQLite .db file")
        while not db_path:
            print("  [!] Database file path cannot be empty.")
            db_path = ask_input("Path to SQLite .db file")

        clean_path = db_path.strip().strip("'\"")
        base_name = os.path.splitext(os.path.basename(clean_path))[0]
        default_out = f"{base_name}_Schema_Reference.xlsx"
        out_excel = ask_input("Output Excel file name", default=default_out)
        return f"sqlite:///{clean_path}", out_excel, None

    # ── 7. DIRECT STRING / RAW CONFIG ────────────────────────────────────────
    else:
        print("\n--- Direct Connection String / Configuration ---")
        print("You can paste:")
        print("  • Standard URI (e.g. oracle+oracledb://..., mssql+pymssql://...)")
        print("  • .NET XML tag (<add name=... connectionString=... />)")
        print("  • JSON config block (ServerName, BootstrapConnection, etc.)")
        raw_str = ask_input("\nPaste Connection String")
        while not raw_str:
            raw_str = ask_input("Paste Connection String")

        out_excel = ask_input("Output Excel file name", default="Database_Schema_Reference.xlsx")
        return raw_str, out_excel, None
