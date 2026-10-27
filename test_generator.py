"""
Test and Verification Script
---------------------------
Creates a test SQLite database mimicking real enterprise tables without any manual descriptions,
then runs generate_schema_excel to prove the automatic schema extraction, semantic learning,
and Excel generation.
"""

import sqlite3
import os
from generate_schema_excel import generate_schema_excel

DB_PATH = "sample_test_database.db"
OUTPUT_EXCEL = "Sample_Database_Schema_Reference.xlsx"

# 1. Create a sample database with representative tables
if os.path.exists(DB_PATH):
    os.remove(DB_PATH)

conn = sqlite3.connect(DB_PATH)
cursor = conn.cursor()

# Table 1: DQR_DETAILS
cursor.execute("""
CREATE TABLE DQR_DETAILS (
    BANK_NAME VARCHAR(100),
    API_KEY VARCHAR(100),
    MERCHANT_ID VARCHAR(100),
    IV_KEY VARCHAR(200),
    DQR_URL VARCHAR(500),
    CHECK_QR_URL VARCHAR(500),
    CALLBACK_URL VARCHAR(500),
    EMAIL_ID VARCHAR(30),
    MOBILE_NO VARCHAR(20),
    MERCHANT_NAME VARCHAR(30),
    TERMINAL_ID VARCHAR(20),
    VPA VARCHAR(20)
);
""")

# Table 2: LOG_USERACTIVITY
cursor.execute("""
CREATE TABLE LOG_USERACTIVITY (
    ACTIVITYID INTEGER PRIMARY KEY,
    USERID INTEGER,
    USERFULLNAME VARCHAR(110),
    IPADDRESS VARCHAR(15),
    ACTIVITYDATE DATETIME,
    ACTIVITYURL VARCHAR(200),
    ACTION VARCHAR(20),
    DETAILS VARCHAR(2000),
    STATUS INTEGER,
    RESPONSEMESSAGE VARCHAR(300),
    SYSTEMID VARCHAR(100)
);
""")

# Table 3: MASTER_TRANSACTIONS
cursor.execute("""
CREATE TABLE MASTER_TRANSACTIONS (
    TRANID25 VARCHAR(25) PRIMARY KEY,
    TABLEID INTEGER,
    TRANID24 VARCHAR(24),
    PLAZAID INTEGER,
    LANEID INTEGER,
    USERID INTEGER,
    SHIFTID INTEGER,
    TAGID VARCHAR(24),
    VRNNUMBER VARCHAR(20),
    VEHICLECLASSID INTEGER,
    TOTAL_AMOUNT DECIMAL(10,2),
    CASHPENALTY DECIMAL(10,2),
    TRANSTARTTIME DATETIME,
    TRANTIME DATETIME,
    CURRENTSTATUSID INTEGER,
    CBY INTEGER,
    CTIME DATETIME,
    MBY INTEGER,
    MTIME DATETIME,
    UPDATEREMARKS VARCHAR(200)
);
""")

# Table 4: UM_PLAZAUSER
cursor.execute("""
CREATE TABLE UM_PLAZAUSER (
    USERID INTEGER PRIMARY KEY,
    GROUPID INTEGER,
    FIRSTNAME VARCHAR(50),
    LASTNAME VARCHAR(50),
    OFFICIALCONTACTNO VARCHAR(20),
    OFFICIALEMAILID VARCHAR(100),
    ISACTIVE INTEGER,
    PASSWORD VARCHAR(1000),
    SALT VARCHAR(1000),
    CBY INTEGER,
    CTIME DATETIME,
    MBY INTEGER,
    MTIME DATETIME
);
""")

conn.commit()
conn.close()
print(f"[+] Sample SQLite database created at {DB_PATH}")

# 2. Run the generator using only the connection string!
conn_str = f"sqlite:///{os.path.abspath(DB_PATH)}"
output_file = generate_schema_excel(
    connection_string=conn_str,
    output_excel_path=OUTPUT_EXCEL
)

print(f"[+] Output successfully generated at {output_file}")
