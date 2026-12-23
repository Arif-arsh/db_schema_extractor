"""
Universal Database Inspector
----------------------------
Connects to any relational database (Oracle, MS SQL, PostgreSQL, MySQL, SQLite, etc.)
or NoSQL database (MongoDB) and extracts table schemas, columns, types, primary keys,
foreign keys, and native database comments.
"""

import sys
import re
from typing import Dict, List, Any, Optional

try:
    from sqlalchemy import create_engine, inspect
    from sqlalchemy.engine import Engine
    HAS_SQLALCHEMY = True
except ImportError:
    HAS_SQLALCHEMY = False

try:
    from pymongo import MongoClient
    HAS_PYMONGO = True
except ImportError:
    HAS_PYMONGO = False


import urllib.parse

def get_best_sqlserver_odbc_driver() -> str:
    """
    Finds the best available SQL Server ODBC driver installed on the Windows system.
    """
    try:
        import pyodbc
        available = pyodbc.drivers()
        for preferred in [
            "ODBC Driver 18 for SQL Server",
            "ODBC Driver 17 for SQL Server",
            "ODBC Driver 13 for SQL Server",
            "SQL Server Native Client 11.0",
            "SQL Server",
        ]:
            if preferred in available:
                return preferred
    except Exception:
        pass
    return "ODBC Driver 17 for SQL Server"


def normalize_connection_string(conn_str: str) -> str:
    """
    Normalizes raw connection strings:
    - Extracts connectionString from .NET XML tags: <add name="..." connectionString="..." />
    - Parses JSON appsettings configurations (ServerName, Database_Name, User_Id, Password, or Windows Auth)
    - Translates .NET Oracle strings (Data Source=...;User Id=...;Password=...) into SQLAlchemy format.
    - Translates .NET SQL Server strings (Server=...;Database=...;User Id=...;Password=... or Trusted_Connection=yes)
    - URL-encodes special characters in passwords (such as '@').
    """
    clean = conn_str.strip()

    # 1. If user pasted .NET XML tag
    xml_match = re.search(r'connectionString\s*=\s*["\']([^"\']+)["\']', clean, re.IGNORECASE)
    if xml_match:
        clean = xml_match.group(1).strip()

    # 2. If user pasted JSON config fragment (e.g., ServerName / BootstrapConnection)
    if ("ServerName" in clean or "Server" in clean) and ("Database_Name" in clean or "Database" in clean or "Initial Catalog" in clean):
        host_m = re.search(r'["\']?(?:ServerName|Server)["\']?\s*:\s*["\']([^"\']+)["\']', clean, re.IGNORECASE)
        db_m = re.search(r'["\']?(?:Database_Name|Database|Initial Catalog)["\']?\s*:\s*["\']([^"\']+)["\']', clean, re.IGNORECASE)
        user_m = re.search(r'["\']?(?:User_Id|UserId|User ID|UID)["\']?\s*:\s*["\']([^"\']+)["\']', clean, re.IGNORECASE)
        pwd_m = re.search(r'["\']?(?:Password|PWD)["\']?\s*:\s*["\']([^"\']+)["\']', clean, re.IGNORECASE)
        is_trusted = bool(re.search(r'["\']?(?:Trusted_Connection|Integrated_Security|Integrated Security)["\']?\s*:\s*(?:true|["\']true["\']|["\']sspi["\']|["\']yes["\']|1)', clean, re.IGNORECASE))

        if host_m and db_m:
            host = host_m.group(1).strip()
            db = db_m.group(1).strip()
            if is_trusted or (not user_m and not pwd_m):
                driver = urllib.parse.quote_plus(get_best_sqlserver_odbc_driver())
                return f"mssql+pyodbc://@{host}/{db}?driver={driver}&trusted_connection=yes&TrustServerCertificate=yes"
            elif user_m and pwd_m:
                user = user_m.group(1).strip()
                pwd = urllib.parse.quote_plus(pwd_m.group(1).strip())
                if "\\" in host:
                    driver = urllib.parse.quote_plus(get_best_sqlserver_odbc_driver())
                    return f"mssql+pyodbc://{user}:{pwd}@{host}/{db}?driver={driver}&TrustServerCertificate=yes"
                return f"mssql+pymssql://{user}:{pwd}@{host}/{db}"

    # 3. Check for .NET Oracle connection string (Data Source=...;User Id=...;Password=...)
    if ("DATA SOURCE=" in clean.upper() or "USER ID=" in clean.upper()) and "SERVER_NAME=" not in clean.upper() and "INTEGRATED SECURITY=" not in clean.upper() and "TRUSTED_CONNECTION=" not in clean.upper():
        user_match = re.search(r'User\s*Id\s*=\s*([^;]+)', clean, re.IGNORECASE)
        pwd_match = re.search(r'Password\s*=\s*([^;]+)', clean, re.IGNORECASE)
        host_match = re.search(r'HOST\s*=\s*([^)\s]+)', clean, re.IGNORECASE)
        port_match = re.search(r'PORT\s*=\s*([^)\s]+)', clean, re.IGNORECASE)
        svc_match = re.search(r'SERVICE_NAME\s*=\s*([^)\s]+)', clean, re.IGNORECASE)
        sid_match = re.search(r'SID\s*=\s*([^)\s]+)', clean, re.IGNORECASE)

        if user_match and pwd_match and (svc_match or sid_match):
            user = user_match.group(1).strip()
            pwd = urllib.parse.quote_plus(pwd_match.group(1).strip())
            host = host_match.group(1).strip() if host_match else "localhost"
            port = port_match.group(1).strip() if port_match else "1521"

            if svc_match:
                svc = svc_match.group(1).strip()
                return f"oracle+oracledb://{user}:{pwd}@{host}:{port}/?service_name={svc}"
            elif sid_match:
                sid = sid_match.group(1).strip()
                return f"oracle+oracledb://{user}:{pwd}@{host}:{port}/?sid={sid}"

    # 4. Check for SQL Server Windows Authentication (.NET / ADO.NET format)
    # e.g.: Server=localhost\SQLEXPRESS;Database=master;Trusted_Connection=True;
    # or: Data Source=.\SQLEXPRESS;Initial Catalog=master;Integrated Security=SSPI;
    is_trusted = bool(re.search(r'(?:Trusted_Connection\s*=\s*(?:yes|true|1)|Integrated\s+Security\s*=\s*(?:true|sspi))', clean, re.IGNORECASE))
    if is_trusted:
        server_m = re.search(r'(?:Server|Data Source|Addr|Address|Network Address)\s*=\s*([^;]+)', clean, re.IGNORECASE)
        db_m = re.search(r'(?:Database|Initial Catalog)\s*=\s*([^;]+)', clean, re.IGNORECASE)
        if server_m and db_m:
            server = server_m.group(1).strip()
            db = db_m.group(1).strip()
            driver = urllib.parse.quote_plus(get_best_sqlserver_odbc_driver())
            return f"mssql+pyodbc://@{server}/{db}?driver={driver}&trusted_connection=yes&TrustServerCertificate=yes"

    # 5. Check for .NET SQL Server key-value string with SQL Auth (Server=...;Database=...;User Id=...;Password=...)
    if ("SERVER=" in clean.upper() or "DATA SOURCE=" in clean.upper()) and ("DATABASE=" in clean.upper() or "INITIAL CATALOG=" in clean.upper()):
        host_m = re.search(r'(?:Server|Data Source|Addr|Address|Network Address)\s*=\s*([^;]+)', clean, re.IGNORECASE)
        db_m = re.search(r'(?:Database|Initial Catalog)\s*=\s*([^;]+)', clean, re.IGNORECASE)
        user_m = re.search(r'(?:User Id|UID)\s*=\s*([^;]+)', clean, re.IGNORECASE)
        pwd_m = re.search(r'(?:Password|PWD)\s*=\s*([^;]+)', clean, re.IGNORECASE)

        if host_m and db_m and user_m and pwd_m:
            host = host_m.group(1).strip()
            db = db_m.group(1).strip()
            user = user_m.group(1).strip()
            pwd = urllib.parse.quote_plus(pwd_m.group(1).strip())
            if "\\" in host:
                driver = urllib.parse.quote_plus(get_best_sqlserver_odbc_driver())
                return f"mssql+pyodbc://{user}:{pwd}@{host}/{db}?driver={driver}&TrustServerCertificate=yes"
            return f"mssql+pymssql://{user}:{pwd}@{host}/{db}"

    return clean


def extract_schema_from_connection_string(conn_str: str, schema_name: Optional[str] = None) -> Dict[str, dict]:
    """
    Dispatcher: analyzes the connection string and uses either MongoDB or SQLAlchemy inspector.
    """
    clean_conn = normalize_connection_string(conn_str)

    # 1. MongoDB check
    if clean_conn.startswith("mongodb://") or clean_conn.startswith("mongodb+srv://"):
        return _inspect_mongodb(clean_conn)

    # 2. SQLite direct path check
    if clean_conn.endswith(".db") or clean_conn.endswith(".sqlite") or clean_conn.endswith(".sqlite3"):
        if not clean_conn.startswith("sqlite:///"):
            clean_conn = f"sqlite:///{clean_conn}"

    # 3. Relational databases via SQLAlchemy
    return _inspect_relational_db(clean_conn, schema_name=schema_name)


def _inspect_relational_db(conn_str: str, schema_name: Optional[str] = None) -> Dict[str, dict]:
    """
    Inspects Oracle, SQL Server, PostgreSQL, MySQL, SQLite via SQLAlchemy.
    """
    if not HAS_SQLALCHEMY:
        raise ImportError("SQLAlchemy is required for inspecting relational databases. Install with: pip install sqlalchemy")

    try:
        engine = create_engine(conn_str)
        inspector = inspect(engine)
    except Exception as e:
        raise ConnectionError(f"Failed to connect to database using '{conn_str}': {e}")

    raw_schema = {}

    # Determine schema if provided or default
    target_schema = schema_name
    try:
        table_names = inspector.get_table_names(schema=target_schema)
    except Exception as e:
        # Fallback to default schema if custom schema fails
        table_names = inspector.get_table_names()

    # Also inspect views if available
    try:
        view_names = inspector.get_view_names(schema=target_schema)
        all_tables = sorted(list(set(table_names + view_names)))
    except Exception:
        all_tables = sorted(table_names)

    for tbl in all_tables:
        # Get existing table comment if supported by DB
        tbl_comment = None
        try:
            comment_dict = inspector.get_table_comment(tbl, schema=target_schema)
            if comment_dict and isinstance(comment_dict, dict):
                tbl_comment = comment_dict.get("text")
        except Exception:
            pass

        # Primary key columns
        pk_cols = set()
        try:
            pk_constraint = inspector.get_pk_constraint(tbl, schema=target_schema)
            if pk_constraint and "constrained_columns" in pk_constraint:
                pk_cols = set(pk_constraint["constrained_columns"])
        except Exception:
            pass

        # Foreign key columns and referenced tables
        fk_map = {}
        try:
            foreign_keys = inspector.get_foreign_keys(tbl, schema=target_schema)
            for fk in foreign_keys:
                constrained = fk.get("constrained_columns", [])
                referred_tbl = fk.get("referred_table", "")
                referred_cols = fk.get("referred_columns", [])
                for idx, col in enumerate(constrained):
                    ref_col = referred_cols[idx] if idx < len(referred_cols) else "ID"
                    fk_map[col] = f"{referred_tbl}.{ref_col}"
        except Exception:
            pass

        # Column definitions
        columns_data = []
        try:
            cols = inspector.get_columns(tbl, schema=target_schema)
            for c in cols:
                c_name = str(c.get("name", ""))
                c_type = str(c.get("type", "VARCHAR"))
                c_pk = c_name in pk_cols or bool(c.get("primary_key", False))
                c_comment = c.get("comment")
                c_fk = fk_map.get(c_name)

                columns_data.append({
                    "name": c_name,
                    "type": c_type,
                    "is_pk": c_pk,
                    "fk_target": c_fk,
                    "comment": c_comment
                })
        except Exception as e:
            print(f"[Warning] Error extracting columns for table {tbl}: {e}")

        raw_schema[tbl] = {
            "purpose": tbl_comment,
            "columns": columns_data
        }

    return raw_schema


def _inspect_mongodb(conn_str: str) -> Dict[str, dict]:
    """
    Connects to MongoDB, retrieves collections, and samples documents to infer schema.
    """
    if not HAS_PYMONGO:
        raise ImportError("pymongo is required for MongoDB inspection. Install with: pip install pymongo")

    try:
        client = MongoClient(conn_str, serverSelectionTimeoutMS=5000)
        # Attempt to determine target db from URI
        default_db_name = client.get_default_database().name if client.get_default_database() else None
    except Exception:
        default_db_name = None

    if not default_db_name:
        # Pick the first non-system database
        db_names = [d for d in client.list_database_names() if d not in ("admin", "local", "config")]
        if not db_names:
            raise ValueError("No user databases found in MongoDB instance.")
        default_db_name = db_names[0]

    db = client[default_db_name]
    collections = sorted(db.list_collection_names())

    raw_schema = {}

    for coll_name in collections:
        coll = db[coll_name]
        # Sample up to 100 documents to discover fields and types
        sample_docs = list(coll.find().limit(100))

        fields_meta = {}
        for doc in sample_docs:
            for k, v in doc.items():
                v_type = type(v).__name__
                if v_type == "ObjectId":
                    type_label = "ObjectId"
                elif v_type == "int":
                    type_label = "NumberInt"
                elif v_type == "float":
                    type_label = "Double"
                elif v_type == "str":
                    type_label = "String"
                elif v_type == "bool":
                    type_label = "Boolean"
                elif v_type == "list":
                    type_label = "Array"
                elif v_type == "dict":
                    type_label = "Object"
                elif "datetime" in v_type.lower():
                    type_label = "Date"
                else:
                    type_label = v_type

                if k not in fields_meta:
                    fields_meta[k] = type_label

        columns_data = []
        # Ensure _id is first if present
        field_names = sorted(fields_meta.keys())
        if "_id" in field_names:
            field_names.remove("_id")
            field_names.insert(0, "_id")

        for f_name in field_names:
            is_pk = (f_name == "_id")
            columns_data.append({
                "name": f_name,
                "type": fields_meta.get(f_name, "String"),
                "is_pk": is_pk,
                "fk_target": None,
                "comment": "Default primary key in MongoDB document" if is_pk else None
            })

        raw_schema[coll_name] = {
            "purpose": f"MongoDB Collection storing documents for {coll_name}",
            "columns": columns_data
        }

    return raw_schema
