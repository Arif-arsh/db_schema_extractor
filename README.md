# Universal Database Schema & Metadata Excel Generator

An automated tool that takes **only a database connection string** (Oracle, Microsoft SQL Server, PostgreSQL, MySQL, SQLite, MongoDB, etc.) and generates a formatted, corporate-grade Excel reference workbook with **no hardcoded static schemas or descriptions**.

---

## 🌟 Key Features

1. **Zero Hardcoded Schemas**: Connects dynamically to any database engine and automatically discovers all tables, collections, columns, data types, primary keys, and foreign keys.
2. **Inbuilt Semantic Description Learner**:
   - First reads any native database comments / metadata (`COMMENT ON TABLE`, `COMMENT ON COLUMN`, SQL Server extended properties).
   - If comments are missing (typical in production), an **inbuilt semantic engine** automatically deduces the purpose and human-readable description for every table and column using token decompounding, cross-industry ontology, and constraint context (PK/FK).
3. **All-in-One Synchronized Export (One Go)**:
   Running the tool automatically creates a **timestamped directory** (`exports/<DB>_export_YYYY-MM-DD_HH-MM-SS/`) containing all 4 deliverables:
   - 📊 **Excel Reference (`.xlsx`)**: Formatted `Schema` + `Table Summary` sheets.
   - 🌐 **Interactive ER Visualizer (`.html`)**: Standalone browser application with search, domain filtering, and click-to-inspect table drawers.
   - 📑 **Architecture Documentation (`.md`)**: Complete Markdown documentation with Mermaid ER diagrams and a Foreign Key relational matrix.
   - 📐 **Mermaid ER Diagram (`.mmd`)**: Clean diagram code ready for Mermaid Live Editor, GitHub, and documentation wikis.
4. **Universal Database Compatibility**:
   - **Oracle Database**
   - **Microsoft SQL Server**
   - **PostgreSQL**
   - **MySQL / MariaDB**
   - **SQLite**
   - **MongoDB** (samples document collections to discover BSON schema, fields, and types)

---

## 🚀 Quick Start

### 1. Automatic Zero-Configuration Setup (Recommended)
You **do not need to install anything manually**.
The script detects missing libraries and automatically installs them via `pip` on its first run:

```bash
python generate_schema_excel.py
```

*(On Windows, you can also simply **double-click `run.bat`** in the project folder!)*

---

### 2. Manual Installation (Optional)
If you prefer installing dependencies in advance:
```bash
pip install -r requirements.txt
```

---

## 💻 How to Use

### 1. Interactive Step-by-Step Wizard (Recommended for Everyone)
Simply run the script with **no arguments**:
```bash
python generate_schema_excel.py
```
The interactive wizard will guide you through:
1. Choosing your database type (**SQL Server, Oracle, PostgreSQL, MySQL, MongoDB, SQLite**).
2. Prompting step-by-step for **Server / Host**, **Port**, **Database Name**, **User ID**, and **Password** (masked input).
3. Automatically handling URL encoding (e.g. `@` in passwords) and generating the spreadsheet!

---

### 2. Command Line / Batch Mode (For CI/CD or Automated Scripts)
You can still pass parameters directly via `--conn`:

#### 1. Oracle
```bash
# Service Name (Standard)
python generate_schema_excel.py --conn "oracle+oracledb://scott:tiger@localhost:1240/?service_name=ORCLPDB1" --out "Oracle_Schema.xlsx"

# SID
python generate_schema_excel.py --conn "oracle+oracledb://scott:tiger@localhost:1240/?sid=XE" --out "Oracle_Schema.xlsx"
```

#### 2. Microsoft SQL Server
```bash
# Windows Authentication (Localhost / Named Instance - No password needed)
python generate_schema_excel.py --conn "Server=.\SQLEXPRESS;Database=master;Trusted_Connection=True;"
# Or:
python generate_schema_excel.py --conn "Server=localhost\SQLEXPRESS;Database=master;Trusted_Connection=True;"

# SQL Server Authentication (User & Password)
python generate_schema_excel.py --conn "mssql+pyodbc://ba:YourPassword@localhost:1240/MyDatabase?driver=ODBC+Driver+17+for+SQL+Server" --out "MSSQL_Schema.xlsx"
```

#### 3. PostgreSQL
```bash
python generate_schema_excel.py --conn "postgresql://postgres:secret@localhost:5432/my_database" --out "Postgres_Schema.xlsx"
```

#### 4. MySQL / MariaDB
```bash
python generate_schema_excel.py --conn "mysql+pymysql://root:password@localhost:3306/my_database" --out "MySQL_Schema.xlsx"
```

#### 5. MongoDB
```bash
python generate_schema_excel.py --conn "mongodb://admin:pass@localhost:27017/my_database" --out "Mongo_Schema.xlsx"
# Or MongoDB Atlas:
python generate_schema_excel.py --conn "mongodb+srv://admin:pass@cluster0.mongodb.net/my_database" --out "Mongo_Schema.xlsx"
```

#### 6. SQLite
```bash
python generate_schema_excel.py --conn "sqlite:///path/to/database.db" --out "SQLite_Schema.xlsx"
```

---

## 🐍 Python Code Usage

You can also import and call it directly from your own Python code:

```python
from generate_schema_excel import generate_schema_excel

# Pass only the connection string and target Excel output path
generate_schema_excel(
    connection_string="oracle+oracledb://user:pass@host:1521/?service_name=ORCL",
    output_excel_path="TotalToll2_Schema_Reference.xlsx"
)
```

---

## 📁 Project Architecture

```
db_schema_extractor/
├── generate_schema_excel.py  # Main entry point (CLI and Python API)
├── db_inspector.py           # Universal inspector (SQLAlchemy & PyMongo)
├── semantic_learner.py       # Built-in inference engine for descriptions & purposes
├── excel_generator.py        # openpyxl generator with exact styling & summary sheet
├── test_generator.py         # Automated verification test script
├── requirements.txt          # Dependencies list
└── README.md                 # Full documentation
```
