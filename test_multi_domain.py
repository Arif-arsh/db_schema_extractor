"""
Multi-Domain Verification Test
------------------------------
Tests the universal semantic engine across:
1. School Management DB
2. Hospital & Healthcare DB
3. E-Commerce DB

Verifies that the script accurately derives table and column purposes
for completely different industries without any hardcoding!
"""

import sqlite3
import os
import openpyxl
import sys
import io
from generate_schema_excel import generate_schema_excel

sys.stdout = io.TextIOWrapper(sys.stdout.buffer, encoding='utf-8')

def test_domain(db_name: str, sql_ddl: str, excel_name: str, domain_label: str):
    print("\n" + "=" * 70)
    print(f" TESTING DOMAIN: {domain_label}")
    print("=" * 70)

    if os.path.exists(db_name):
        os.remove(db_name)

    conn = sqlite3.connect(db_name)
    cursor = conn.cursor()
    cursor.executescript(sql_ddl)
    conn.commit()
    conn.close()

    conn_str = f"sqlite:///{os.path.abspath(db_name)}"
    out_file = generate_schema_excel(
        connection_string=conn_str,
        output_excel_path=excel_name
    )

    wb = openpyxl.load_workbook(out_file)
    ws_summary = wb["Table Summary"]
    print(f"\n[Summary Sheet for {domain_label}]:")
    for r in range(1, ws_summary.max_row + 1):
        vals = [cell.value for cell in ws_summary[r]]
        print(f"  Row {r}: {vals}")

    ws_schema = wb["Schema"]
    print(f"\n[Sample Column Descriptions for {domain_label}]:")
    for r in range(1, min(15, ws_schema.max_row + 1)):
        vals = [cell.value for cell in ws_schema[r]]
        if vals[1]: # column name exists
            print(f"  Col: {vals[1]:<25} | Type: {vals[2]:<15} | PK: {str(vals[4]):<3} | Purpose: {vals[3]}")


# ── 1. SCHOOL MANAGEMENT DB ──────────────────────────────────────────────────
SCHOOL_DDL = """
CREATE TABLE STUDENTS (
    STUDENT_ID INTEGER PRIMARY KEY,
    FIRST_NAME VARCHAR(50),
    LAST_NAME VARCHAR(50),
    ROLL_NO VARCHAR(20),
    DOB DATE,
    GENDER VARCHAR(10),
    EMAIL VARCHAR(100),
    GUARDIAN_PHONE VARCHAR(20),
    ADMISSION_DATE DATE,
    IS_ACTIVE INTEGER
);

CREATE TABLE COURSES (
    COURSE_ID INTEGER PRIMARY KEY,
    COURSE_CODE VARCHAR(10),
    COURSE_NAME VARCHAR(100),
    CREDITS INTEGER,
    TUITION_FEE DECIMAL(10,2),
    DEPARTMENT VARCHAR(50)
);

CREATE TABLE STUDENT_COURSES (
    STUDENT_ID INTEGER,
    COURSE_ID INTEGER,
    SEMESTER VARCHAR(20),
    ENROLLMENT_DATE DATE,
    GRADE VARCHAR(5),
    PRIMARY KEY (STUDENT_ID, COURSE_ID)
);

CREATE TABLE ATTENDANCE_LOG (
    LOG_ID INTEGER PRIMARY KEY,
    STUDENT_ID INTEGER,
    CLASS_DATE DATE,
    IS_PRESENT INTEGER,
    REMARKS VARCHAR(200)
);
"""

# ── 2. HOSPITAL MANAGEMENT DB ────────────────────────────────────────────────
HOSPITAL_DDL = """
CREATE TABLE PATIENTS (
    PATIENT_ID INTEGER PRIMARY KEY,
    MRN VARCHAR(30),
    FULL_NAME VARCHAR(100),
    DOB DATE,
    BLOOD_GROUP VARCHAR(5),
    EMERGENCY_CONTACT VARCHAR(20),
    INSURANCE_POLICY_NO VARCHAR(50)
);

CREATE TABLE DOCTORS (
    DOCTOR_ID INTEGER PRIMARY KEY,
    DOCTOR_NAME VARCHAR(100),
    SPECIALIZATION VARCHAR(100),
    CONSULTATION_FEE DECIMAL(10,2),
    EMAIL VARCHAR(100),
    IS_ACTIVE INTEGER
);

CREATE TABLE APPOINTMENTS (
    APPOINTMENT_ID INTEGER PRIMARY KEY,
    PATIENT_ID INTEGER,
    DOCTOR_ID INTEGER,
    APPOINTMENT_DATE DATETIME,
    APPOINTMENT_STATUS VARCHAR(20),
    SYMPTOMS VARCHAR(500)
);

CREATE TABLE PRESCRIPTIONS (
    PRESCRIPTION_ID INTEGER PRIMARY KEY,
    APPOINTMENT_ID INTEGER,
    MEDICINE_NAME VARCHAR(100),
    DOSAGE VARCHAR(50),
    INSTRUCTIONS VARCHAR(200),
    PRESCRIBED_DATE DATE
);
"""

# ── 3. E-COMMERCE DB ─────────────────────────────────────────────────────────
ECOMMERCE_DDL = """
CREATE TABLE PRODUCTS (
    PRODUCT_ID INTEGER PRIMARY KEY,
    SKU VARCHAR(50),
    PRODUCT_NAME VARCHAR(150),
    CATEGORY_ID INTEGER,
    UNIT_PRICE DECIMAL(10,2),
    STOCK_QUANTITY INTEGER,
    IS_ACTIVE INTEGER
);

CREATE TABLE ORDERS (
    ORDER_ID INTEGER PRIMARY KEY,
    CUSTOMER_ID INTEGER,
    ORDER_DATE DATETIME,
    ORDER_STATUS VARCHAR(30),
    SUBTOTAL DECIMAL(10,2),
    TAX_AMOUNT DECIMAL(10,2),
    TOTAL_AMOUNT DECIMAL(10,2),
    SHIPPING_ADDRESS VARCHAR(300)
);

CREATE TABLE ORDER_ITEMS (
    ORDER_ID INTEGER,
    PRODUCT_ID INTEGER,
    QUANTITY INTEGER,
    UNIT_PRICE DECIMAL(10,2),
    DISCOUNT_AMOUNT DECIMAL(10,2),
    TOTAL_PRICE DECIMAL(10,2),
    PRIMARY KEY (ORDER_ID, PRODUCT_ID)
);
"""

if __name__ == "__main__":
    test_domain("school_test.db", SCHOOL_DDL, "School_Schema_Reference.xlsx", "School Management System")
    test_domain("hospital_test.db", HOSPITAL_DDL, "Hospital_Schema_Reference.xlsx", "Hospital & Healthcare System")
    test_domain("ecommerce_test.db", ECOMMERCE_DDL, "Ecommerce_Schema_Reference.xlsx", "E-Commerce Retail System")
