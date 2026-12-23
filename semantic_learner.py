"""
Universal Semantic Inference Engine  v3.0
==========================================
Automatically infers the business purpose and responsibility of every table
and column across ANY database schema, regardless of domain, naming style,
or database engine (Oracle, SQL Server, PostgreSQL, MySQL, SQLite, MongoDB).

Architecture:
────────────────────────────────────────────────────────────────────────────
 Layer 0 · Native Metadata          — Uses COMMENT ON TABLE/COLUMN if present.
 Layer 1 · Dialect Normalizer       — Strips engine-specific quoting, collations,
                                       Oracle NVARCHAR2/NUMBER, SQL Server [],
                                       and normalizes to a clean type label.
 Layer 2 · Morphological Tokenizer  — Decompounds any naming convention:
                                       snake_case, SCREAMING_SNAKE, camelCase,
                                       PascalCase, Hungarian, or run-together.
 Layer 3 · Vocabulary Matcher       — ~700-entry curated cross-domain lexicon
                                       covering 12+ industries with acronyms,
                                       suffix patterns, and prefix patterns.
 Layer 4 · Schema-Context Graph     — Analyzes the FULL schema together:
                                       domain auto-detection (10 domains),
                                       FK relationship graph, junction/lookup
                                       classification, audit/history tagging.
 Layer 5 · Column Type-Aware Rules  — 30+ column-level inference rules that
                                       combine name tokens AND SQL data type
                                       to resolve ambiguity (e.g., CHAR(1) → flag).
 Layer 6 · AI Domain Synthesizer    — Optional: Gemini / OpenAI / local Ollama
                                       REST call to enrich any remaining
                                       low-confidence descriptions.
────────────────────────────────────────────────────────────────────────────
"""

import re
import os
import json
import urllib.request
import urllib.error
from collections import Counter
from typing import Dict, List, Optional, Tuple, Any, Set


# ── LAYER 1: DIALECT TYPE NORMALIZER ─────────────────────────────────────────
def normalize_sql_type(raw_type: str) -> str:
    """
    Strips database-engine–specific quoting, collation clauses, precision,
    and synonyms, returning a clean canonical type label.

    Handles:
    • Oracle:     NVARCHAR2, NUMBER, VARCHAR2, DATE
    • SQL Server: NVARCHAR, UNIQUEIDENTIFIER, BIT, MONEY, DATETIME2, [NVARCHAR]
    • PostgreSQL: TIMESTAMPTZ, SERIAL, BYTEA, TEXT
    • MySQL:      TINYINT, ENUM, SET
    • General:    COLLATE "...", (precision), brackets, quotes
    """
    if not raw_type:
        return "VARCHAR"
    t = raw_type.strip()
    # Remove SQL Server square brackets: [NVARCHAR](100) -> NVARCHAR(100) -> NVARCHAR
    t = re.sub(r'^\[([^\]]+)\]', r'\1', t)
    # Remove remaining stray brackets
    t = re.sub(r'[\[\]]', '', t)
    # Remove double quotes
    t = t.strip('"\'')
    # Remove COLLATE clause (e.g., COLLATE "SQL_Latin1_General_CP1_CI_AS")
    t = re.sub(r'\s+COLLATE\s+\S+', '', t, flags=re.IGNORECASE)
    # Remove precision/length e.g., VARCHAR(255), NUMBER(10,2)
    t = re.sub(r'\s*\([^)]*\)', '', t)
    # Canonical aliases
    aliases = {
        "NVARCHAR2": "NVARCHAR",
        "VARCHAR2": "VARCHAR",
        "NUMBER": "DECIMAL",
        "FLOAT4": "FLOAT",
        "FLOAT8": "DOUBLE",
        "INT2": "SMALLINT",
        "INT4": "INT",
        "INT8": "BIGINT",
        "BOOL": "BOOLEAN",
        "DATETIME2": "DATETIME",
        "TIMESTAMPTZ": "TIMESTAMP",
        "TIMESTAMP WITH TIME ZONE": "TIMESTAMP",
        "UNIQUEIDENTIFIER": "UUID",
        "MONEY": "DECIMAL",
        "SMALLMONEY": "DECIMAL",
        "TINYINT": "SMALLINT",
        "MEDIUMINT": "INT",
        "SERIAL": "INT",
        "BIGSERIAL": "BIGINT",
        "BYTEA": "BLOB",
        "CLOB": "TEXT",
        "NCLOB": "TEXT",
        "NCHAR": "CHAR",
        "BIT": "BOOLEAN",
    }
    upper = t.strip().upper()
    return aliases.get(upper, upper)


def _is_type(canonical: str, *type_groups: str) -> bool:
    """True if the normalized type belongs to one of the named type groups."""
    group_map = {
        "text":    {"VARCHAR", "NVARCHAR", "CHAR", "TEXT", "CLOB"},
        "numeric": {"INT", "BIGINT", "SMALLINT", "DECIMAL", "FLOAT", "DOUBLE", "REAL"},
        "boolean": {"BOOLEAN"},
        "date":    {"DATE", "DATETIME", "TIMESTAMP", "TIME"},
        "blob":    {"BLOB", "IMAGE", "VARBINARY", "BINARY"},
        "uuid":    {"UUID"},
    }
    for g in type_groups:
        if canonical in group_map.get(g, {canonical}):
            return True
    return False


# ── UNIVERSAL ACRONYM & SUFFIX LEXICON ────────────────────────────────────────
# Each entry: "TOKEN": "Human-readable meaning"
ACRONYMS: Dict[str, str] = {
    # ── System / Technical ────────────────────────────────────────────────────
    "ID":              "Unique identifier",
    "UID":             "Unique identifier",
    "UUID":            "Universally Unique Identifier (UUID)",
    "GUID":            "Globally Unique Identifier (GUID)",
    "PK":              "Primary key",
    "FK":              "Foreign key reference",
    "REF":             "Reference code or number",
    "SEQ":             "Sequence order number",
    "IDX":             "Index or sort order",
    "OBJ":             "Object reference or handle",
    "URL":             "Web URL or endpoint address",
    "URI":             "Uniform Resource Identifier",
    "IP":              "IP address",
    "PORT":            "Network port number",
    "HOST":            "Hostname or server address",
    # ── Common Compressed Oracle / SQL Server Abbreviations ──────────────────
    "VEH":             "Vehicle",
    "VEHS":            "Vehicles",
    "CUST":            "Customer",
    "CUSTMR":          "Customer",
    "TXN":             "Transaction",
    "TRANS":           "Transaction",
    "TRXN":            "Transaction",
    "ACCT":            "Account",
    "ACCT_NO":         "Account number",
    "AUTH":            "Authentication or authorisation",
    "CRTD":            "Created",
    "CRT":             "Created",
    "UPDTD":           "Updated",
    "UPD":             "Updated",
    "DLTD":            "Deleted",
    "DLT":             "Deleted",
    "UTC":             "Coordinated Universal Time (UTC)",
    "CURR":            "Currency",
    "CCY":             "Currency code",
    "AMT":             "Amount",
    "BAL":             "Balance",
    "PYMT":            "Payment",
    "PMT":             "Payment",
    "RCV":             "Received",
    "RCVD":            "Received",
    "SND":             "Sent",
    "SNDR":            "Sender",
    "RCVR":            "Receiver",
    "ORD":             "Order",
    "INVT":            "Inventory",
    "INV":             "Invoice",
    "PROD":            "Product",
    "CAT":             "Category",
    "SUB_CAT":         "Sub-category",
    "DEPT":            "Department",
    "DIV":             "Division",
    "LOC":             "Location",
    "GEO":             "Geographic location",
    "ADDR":            "Address",
    "TEL":             "Telephone number",
    "MOB":             "Mobile number",
    "PROF":            "Profile",
    "DESC":            "Description",
    "DESCR":           "Description",
    "NM":              "Name",
    "NME":             "Name",
    "CD":              "Code",
    "FLG":             "Flag indicator",
    "IND":             "Indicator flag",
    "TXT":             "Text description",
    "DT":              "Date",
    "DTM":             "Date-time",
    "TS":              "Timestamp",
    "PCT":             "Percentage",
    "PERC":            "Percentage",
    "TOT":             "Total",
    "MAX":             "Maximum value",
    "MIN":             "Minimum value",
    "AVG":             "Average value",
    "CNT":             "Count",
    "QTY":             "Quantity",
    "SRC":             "Source",
    "TGT":             "Target",
    "DEST":            "Destination",
    "GRP":             "Group",
    "SEG":             "Segment",
    "PRIO":            "Priority",
    "RANK":            "Rank or position",
    "VER":             "Version",
    "REV":             "Revision",
    "RGN":             "Region",
    "ZONE":            "Zone",
    "LANG":            "Language",
    "EXCH":            "Exchange rate",
    "JSON":            "Structured JSON payload",
    "XML":             "Structured XML document",
    "BLOB":            "Binary large object (file/image data)",
    "HASH":            "Cryptographic hash value",
    "PWD":             "Encrypted password credential",
    "PASSWORD":        "Hashed and salted password credential",
    "SALT":            "Cryptographic salt for password hashing",
    "TOKEN":           "Authentication or session token",
    "OTP":             "One-Time Password for verification",
    "API_KEY":         "API authentication access key",
    "SECRET":          "Secret credential or API secret",
    "CONFIG":          "Configuration settings payload",
    "PAYLOAD":         "Message or event data payload",
    "ENV":             "Environment label (DEV/TEST/PROD)",
    "VERSION":         "Record or schema version number",
    "VER":             "Version identifier",
    "REVISION":        "Document or record revision number",
    "CHECKSUM":        "Data integrity checksum",

    # ── Audit & Lifecycle ─────────────────────────────────────────────────────
    "CREATED_AT":      "Timestamp when the record was created",
    "UPDATED_AT":      "Timestamp when the record was last modified",
    "DELETED_AT":      "Soft-delete timestamp",
    "CREATED_BY":      "User who created the record",
    "UPDATED_BY":      "User who last updated the record",
    "DELETED_BY":      "User who soft-deleted the record",
    "CBY":             "Created-by user reference",
    "CTIME":           "Record creation timestamp",
    "CDATE":           "Record creation date",
    "MBY":             "Last-modified-by user reference",
    "MTIME":           "Last modification timestamp",
    "MDATE":           "Last modification date",
    "IS_ACTIVE":       "Active status flag (1=active, 0=inactive)",
    "ISACTIVE":        "Active status flag (1=active, 0=inactive)",
    "ACTIVE_FLG":      "Active status flag",
    "IS_DELETED":      "Soft-delete flag (1=deleted, 0=exists)",
    "IS_ARCHIVED":     "Archive flag (1=archived)",
    "ROW_VERSION":     "Optimistic-concurrency row version",
    "TENANT_ID":       "Multi-tenant organisation identifier",

    # ── Demographics ──────────────────────────────────────────────────────────
    "DOB":             "Date of birth",
    "DOD":             "Date of death",
    "DOJ":             "Date of joining",
    "DOR":             "Date of retirement or resignation",
    "DOA":             "Date of admission or arrival",
    "GENDER":          "Gender designation of the person",
    "SEX":             "Biological sex classification",
    "BLOOD_GROUP":     "ABO blood group type (e.g., A+, O-)",
    "SSN":             "Social Security Number",
    "SIN":             "Social Insurance Number (Canada)",
    "NIC":             "National Identity Card number",
    "TIN":             "Tax Identification Number",
    "PAN":             "Permanent Account Number",
    "AADHAAR":         "Indian national unique identification number",
    "PASSPORT_NO":     "Passport document number",
    "DL_NO":           "Driver's licence number",
    "ZIP":             "Postal ZIP code",
    "PINCODE":         "Postal PIN code",
    "POSTCODE":        "Postal code",

    # ── School / Academic ─────────────────────────────────────────────────────
    "ROLL_NO":         "Student roll / seat number",
    "ROLL_NUMBER":     "Student roll / registration number",
    "REG_NO":          "Registration number",
    "ENROLL_NO":       "Enrollment number",
    "GPA":             "Grade Point Average",
    "CGPA":            "Cumulative Grade Point Average",
    "SGPA":            "Semester Grade Point Average",
    "CREDITS":         "Academic credit hours for the course",
    "SEMESTER":        "Academic semester (e.g., Fall 2024)",
    "GRADE":           "Letter grade or mark awarded",
    "MARKS":           "Marks or points scored",
    "MAX_MARKS":       "Maximum marks possible for the assessment",
    "PASSING_MARKS":   "Minimum marks required to pass",

    # ── Hospital / Healthcare / Clinical ──────────────────────────────────────
    "MRN":             "Medical Record Number — unique patient hospital ID",
    "UHID":            "Unique Hospital Identification Number",
    "OPD_NO":          "Outpatient Department visit number",
    "IPD_NO":          "Inpatient admission number",
    "ICU":             "Intensive Care Unit designation",
    "ICD_CODE":        "ICD diagnostic classification code",
    "ICD10":           "ICD-10 diagnostic code",
    "CPT_CODE":        "Current Procedural Terminology billing code",
    "LOINC":           "LOINC laboratory observation identifier",
    "BP":              "Blood pressure reading (systolic/diastolic mmHg)",
    "HR":              "Heart rate in beats per minute",
    "RR":              "Respiratory rate in breaths per minute",
    "SPO2":            "Blood oxygen saturation percentage",
    "TEMP":            "Body temperature reading",
    "BMI":             "Body Mass Index",
    "HEIGHT":          "Patient height measurement",
    "WEIGHT":          "Patient weight measurement",
    "DOSAGE":          "Prescribed medication dosage amount",
    "FREQUENCY":       "Medication administration frequency",
    "DURATION":        "Treatment or prescription duration",
    "NPI":             "National Provider Identifier (US healthcare)",

    # ── E-Commerce / Retail / Inventory / Logistics ───────────────────────────
    "SKU":             "Stock Keeping Unit — product inventory code",
    "UPC":             "Universal Product Code barcode",
    "EAN":             "International Article Number (EAN-13 barcode)",
    "ISBN":            "International Standard Book Number",
    "ASIN":            "Amazon Standard Identification Number",
    "MPN":             "Manufacturer Part Number",
    "QTY":             "Quantity of units",
    "QTY_ON_HAND":     "Available stock quantity on hand",
    "REORDER_LEVEL":   "Stock level that triggers a reorder",
    "UOM":             "Unit of Measure (kg, pcs, litres…)",
    "MSRP":            "Manufacturer's Suggested Retail Price",
    "RRP":             "Recommended Retail Price",
    "COGS":            "Cost of Goods Sold",
    "TAX":             "Tax amount or rate",
    "VAT":             "Value Added Tax amount or percentage",
    "GST":             "Goods and Services Tax amount or rate",
    "HSN":             "Harmonised System Nomenclature code",
    "AWB":             "Air Waybill / shipment tracking number",
    "POD":             "Proof of Delivery",
    "ETA":             "Estimated Time of Arrival",
    "ETD":             "Estimated Time of Departure",
    "LR_NO":           "Lorry Receipt number for freight",
    "BOL":             "Bill of Lading document number",
    "WMS":             "Warehouse Management System reference",
    "PO_NO":           "Purchase Order number",
    "GRN_NO":          "Goods Receipt Note number",

    # ── HR / Payroll / Workforce ──────────────────────────────────────────────
    "EMP_ID":          "Employee identification number",
    "EMPNO":           "Employee number",
    "DEPTNO":          "Department number",
    "HIREDATE":        "Date employee was hired",
    "DOJ":             "Date of joining",
    "SAL":             "Monthly salary amount",
    "COMM":            "Sales commission amount",
    "PF":              "Provident Fund contribution amount",
    "ESI":             "Employee State Insurance contribution",
    "TDS":             "Tax Deducted at Source amount",
    "CTC":             "Cost-to-Company compensation package",
    "BASIC":           "Basic salary component",
    "HRA":             "House Rent Allowance component",
    "DA":              "Dearness Allowance component",
    "LOP":             "Loss-of-Pay deduction days",
    "LWP":             "Leave Without Pay days",
    "OT_HOURS":        "Overtime hours worked",
    "PROBATION":       "Probation period status or duration",
    "NPS":             "National Pension Scheme contribution",

    # ── Banking / Finance / Accounting ────────────────────────────────────────
    "ACCT_NO":         "Bank account number",
    "IBAN":            "International Bank Account Number",
    "BIC":             "Bank Identifier Code (SWIFT/BIC)",
    "SWIFT":           "SWIFT/BIC financial routing code",
    "IFSC":            "Indian Financial System Code (RTGS/NEFT routing)",
    "SORT_CODE":       "UK bank sort code",
    "ROUTING_NO":      "US bank ABA routing number",
    "CCN":             "Credit/Debit card number (masked)",
    "CVV":             "Card Verification Value",
    "MICR":            "Magnetic Ink Character Recognition code",
    "EMI":             "Equated Monthly Instalment amount",
    "APR":             "Annual Percentage Rate",
    "LTV":             "Loan-to-Value ratio",
    "NPL":             "Non-Performing Loan flag",
    "NAV":             "Net Asset Value",
    "GL_CODE":         "General Ledger account code",
    "COST_CENTER":     "Accounting cost centre code",
    "PROFIT_CENTER":   "Accounting profit centre code",
    "FISCAL_YEAR":     "Financial or fiscal year identifier",
    "PERIOD":          "Accounting period number",
    "DR":              "Debit entry amount",
    "CR":              "Credit entry amount",

    # ── Toll / Traffic / Transport ────────────────────────────────────────────
    "VEHICLE_NO":      "Vehicle registration plate number",
    "VRN":             "Vehicle Registration Number",
    "VIN":             "Vehicle Identification Number",
    "AXLE":            "Number of vehicle axles",
    "LANE_ID":         "Toll lane or traffic lane identifier",
    "PLAZA_ID":        "Toll plaza or checkpoint identifier",
    "ETC":             "Electronic Toll Collection identifier",
    "RFID":            "RFID transponder tag identifier",
    "FASTAG":          "FASTag RFID tag identifier (India)",
    "TOLL_AMT":        "Toll fee amount collected",
    "TRANSACTION_ID":  "Unique toll/payment transaction identifier",
    "ENTRY_TIME":      "Vehicle entry timestamp",
    "EXIT_TIME":       "Vehicle exit timestamp",
    "JOURNEY_DIST":    "Calculated journey distance",
    "SPEED":           "Vehicle speed measurement",
    "ANPR":            "Automatic Number Plate Recognition result",
    "EXEMPTION_CODE":  "Toll exemption or concession category code",
    "VEH_CLASS":       "Vehicle classification category",
    "PASS_TYPE":       "Travel pass or subscription type",
    "WALLET_BAL":      "Prepaid wallet balance amount",

    # ── Telecom / IoT / Events ────────────────────────────────────────────────
    "MSISDN":          "Mobile Subscriber ISDN number (phone number)",
    "IMEI":            "International Mobile Equipment Identity",
    "IMSI":            "International Mobile Subscriber Identity",
    "ICCID":           "SIM card serial number",
    "CELL_ID":         "Mobile network cell identifier",
    "SIGNAL_STRENGTH": "Radio signal strength (dBm)",
    "LATITUDE":        "Geographic latitude coordinate",
    "LONGITUDE":       "Geographic longitude coordinate",
    "ALTITUDE":        "Geographic altitude in metres",
    "SENSOR_ID":       "IoT sensor device identifier",
    "READING":         "Sensor measurement reading value",
    "THRESHOLD":       "Alert or trigger threshold value",

    # ── General Shorthand Suffixes (used as independent tokens) ───────────────
    "AMT":    "amount",
    "BAL":    "balance",
    "NO":     "number",
    "NBR":    "number",
    "NUM":    "number",
    "NM":     "name",
    "NME":    "name",
    "CD":     "code",
    "CDe":    "code",
    "TXT":    "text description",
    "DESC":   "description",
    "DESCR":  "description",
    "FLG":    "flag",
    "IND":    "indicator flag",
    "INDIC":  "indicator",
    "PCT":    "percentage",
    "PERC":   "percentage",
    "QTY":    "quantity",
    "DTM":    "date-time",
    "DT":     "date",
    "TS":     "timestamp",
    "STR":    "string value",
    "VAL":    "value",
    "ADDR":   "address",
    "CTY":    "city",
    "ST":     "state",
    "CNT":    "count",
    "CNT_":   "count",
    "AVG":    "average",
    "MAX":    "maximum",
    "MIN":    "minimum",
    "SUM":    "sum total",
    "TOT":    "total",
    "GRP":    "group",
    "CAT":    "category",
    "SUB":    "sub-category or subdivision",
    "SEG":    "segment",
    "PRIO":   "priority level",
    "RANK":   "rank or order position",
    "SRC":    "source",
    "TGT":    "target",
    "DEST":   "destination",
    "ORG":    "organisation",
    "DEPT":   "department",
    "DIV":    "division",
    "UNIT":   "organisational unit",
    "LOC":    "location",
    "RGN":    "region",
    "ZONE":   "zone",
    "AREA":   "area",
    "LANG":   "language",
    "CURR":   "currency",
    "CCY":    "currency code",
    "EXCH":   "exchange rate",
}

# ── DOMAIN VOCABULARY (for morphological decompounding) ──────────────────────
# Sorted longest-first ensures greedy longest-match wins.
DOMAIN_VOCAB: List[str] = sorted({
    # School / Academic
    "STUDENT", "TEACHER", "INSTRUCTOR", "PROFESSOR", "FACULTY", "LECTURER",
    "PRINCIPAL", "GUARDIAN", "PARENT",
    "COURSE", "SUBJECT", "CLASS", "CLASSROOM", "SECTION", "BATCH", "DIVISION",
    "GRADE", "MARK", "MARKS", "SCORE", "EXAM", "EXAMINATION", "QUIZ", "ASSIGNMENT",
    "SUBMISSION", "ATTENDANCE", "ENROLLMENT", "ENROLMENT", "ADMISSION", "DROPOUT",
    "SEMESTER", "TERM", "SESSION", "ACADEMIC", "CURRICULUM", "SYLLABUS", "MODULE",
    "LESSON", "TIMETABLE", "SCHEDULE", "ROSTER", "DEGREE", "DIPLOMA", "CERTIFICATION",
    "MAJOR", "MINOR", "DEPARTMENT", "CAMPUS", "INSTITUTE", "COLLEGE", "UNIVERSITY",
    "SCHOOL", "HOSTEL", "DORMITORY", "LIBRARY", "BOOK", "BORROW", "RETURN",
    "SCHOLARSHIP", "TUITION", "FEE", "FEES", "CREDIT", "LECTURE", "ALUMNI",
    # Hospital / Healthcare
    "PATIENT", "DOCTOR", "PHYSICIAN", "SURGEON", "NURSE", "PHARMACIST", "RADIOLOGIST",
    "PARAMEDIC", "THERAPIST", "DIETITIAN", "MIDWIFE", "ORDERLY",
    "APPOINTMENT", "CONSULTATION", "DIAGNOSIS", "TREATMENT", "PRESCRIPTION",
    "MEDICINE", "MEDICATION", "DRUG", "DOSAGE", "ALLERGY", "SYMPTOM", "DISEASE",
    "CONDITION", "PROCEDURE", "SURGERY", "OPERATION", "DISCHARGE", "ADMISSION",
    "WARD", "BED", "ROOM", "CLINIC", "HOSPITAL", "EMERGENCY", "AMBULANCE",
    "LAB", "LABORATORY", "SPECIMEN", "SAMPLE", "TEST", "RESULT", "REPORT",
    "VITALS", "PULSE", "PRESSURE", "BLOOD", "GLUCOSE", "CHOLESTEROL",
    "VACCINE", "IMMUNIZATION", "VACCINATION", "TRIAGE", "INSURANCE", "CLAIM",
    "COVERAGE", "COPAY", "DEDUCTIBLE",
    # E-Commerce / Retail / Inventory
    "PRODUCT", "ITEM", "VARIANT", "SKU", "BRAND", "CATEGORY", "SUBCATEGORY",
    "CATALOG", "INVENTORY", "WAREHOUSE", "STOCK", "BIN", "SHELF", "AISLE",
    "SUPPLIER", "VENDOR", "MANUFACTURER", "DISTRIBUTOR",
    "CUSTOMER", "BUYER", "SELLER", "MERCHANT",
    "CART", "BASKET", "ORDER", "CHECKOUT", "PAYMENT", "INVOICE", "RECEIPT",
    "DISCOUNT", "COUPON", "VOUCHER", "PROMOTION", "PROMO", "REFUND", "RETURN",
    "SHIPMENT", "SHIPPING", "CARRIER", "TRACKING", "DELIVERY", "COURIER",
    "PARCEL", "PACKAGE", "CONSIGNMENT",
    "REVIEW", "RATING", "WISHLIST", "FAVORITE",
    # HR / Payroll
    "EMPLOYEE", "WORKER", "STAFF", "CANDIDATE", "APPLICANT", "INTERN",
    "DESIGNATION", "POSITION", "TITLE", "LEVEL",
    "SALARY", "WAGE", "PAYROLL", "PAYSLIP", "COMPENSATION", "BONUS",
    "COMMISSION", "DEDUCTION", "ALLOWANCE", "OVERTIME",
    "APPRAISAL", "PERFORMANCE", "REVIEW",
    "LEAVE", "VACATION", "HOLIDAY", "ABSENCE", "TIMESHEET",
    "CLOCKIN", "CLOCKOUT", "ATTENDANCE", "SHIFT", "ROSTER",
    "RESIGNATION", "TERMINATION", "RETIREMENT", "CONTRACT", "PROBATION",
    # Banking / Finance
    "ACCOUNT", "LEDGER", "JOURNAL", "BALANCE", "STATEMENT",
    "TRANSACTION", "TRANSFER", "DEPOSIT", "WITHDRAWAL",
    "LOAN", "MORTGAGE", "PRINCIPAL", "INTEREST", "INSTALMENT",
    "CARD", "DEBIT", "CREDIT", "CURRENCY", "EXCHANGE",
    "BENEFICIARY", "PAYEE", "PAYER", "BRANCH", "BANK", "VAULT",
    "ASSET", "LIABILITY", "EQUITY", "REVENUE", "EXPENSE", "BUDGET",
    "INVOICE", "RECEIPT", "VOUCHER", "JOURNAL",
    # Toll / Traffic / Transport
    "VEHICLE", "LANE", "PLAZA", "TOLL", "RFID", "FASTAG",
    "ENTRY", "EXIT", "JOURNEY", "SPEED", "AXLE", "PASS",
    "TRANSACTION", "COLLECTION", "EXEMPTION", "PENALTY",
    # General Enterprise / Technical
    "USER", "ROLE", "GROUP", "PERMISSION", "PRIVILEGE", "PROFILE",
    "TENANT", "ORGANIZATION", "COMPANY", "SUBSIDIARY",
    "AUDIT", "HISTORY", "LOG", "TRACKING", "EVENT",
    "CONFIG", "CONFIGURATION", "SETTING", "PREFERENCE",
    "NOTIFICATION", "ALERT", "MESSAGE", "INBOX",
    "DOCUMENT", "FILE", "ATTACHMENT", "IMAGE", "PHOTO", "VIDEO",
    "COMMENT", "NOTE", "TAG", "LABEL",
    "MAPPING", "LOOKUP", "REFERENCE",
    "STAGE", "METHOD", "CHANNEL", "MEDIUM",
    "FIRST", "LAST", "MIDDLE", "FULL",
    "NAME", "TITLE", "DESCRIPTION", "SUMMARY", "DETAIL", "REMARKS", "REASON",
    "ACTION", "URL", "LINK", "PATH",
    "EMAIL", "PHONE", "MOBILE", "CONTACT", "ADDRESS", "STREET",
    "CITY", "STATE", "COUNTRY", "POSTAL", "REGION",
    "LOCATION", "LATITUDE", "LONGITUDE",
    "START", "END", "FROM", "TO",
    "DATE", "TIME", "DATETIME", "TIMESTAMP", "EXPIRY", "EXPIRATION", "VALIDITY",
    "COUNT", "TOTAL", "AMOUNT", "PRICE", "COST", "RATE",
    "PERCENT", "VALUE", "NUMBER", "CODE", "KEY",
    "STATUS", "TYPE", "CATEGORY", "KIND", "CLASS", "PRIORITY", "RANK",
    "SEQUENCE", "ORDER", "INDEX", "VERSION", "REVISION",
    "SOURCE", "TARGET", "DESTINATION",
    "ACTIVE", "ENABLED", "VISIBLE", "DELETED", "ARCHIVED",
    "FLAG", "INDICATOR", "METRIC", "SCORE", "WEIGHT",
    "REPORT", "DASHBOARD", "WIDGET", "CHART",
}, key=len, reverse=True)


# ── LAYER 2: MORPHOLOGICAL TOKENIZER ─────────────────────────────────────────
def split_tokens(raw_name: str) -> List[str]:
    """
    Decompounds any identifier into a list of clean English title-cased tokens.

    Supported naming styles:
      • snake_case / SCREAMING_SNAKE_CASE:  ORD_SHIPPING_ADDRESS → [Order, Shipping, Address]
      • camelCase / PascalCase:             orderShippingAddress → [Order, Shipping, Address]
      • Hungarian prefix:                   strCustomerName → [Customer, Name]
      • Run-together uppercase:             PATIENTADMISSIONDATE → [Patient, Admission, Date]
      • Mixed:                              CUST_TXN_ID → [Customer, Transaction, Id]
    """
    name = raw_name.strip()
    if not name:
        return []

    upper = name.upper()

    # 0. Direct acronym lookup (e.g. "MRN", "SKU")
    if upper in ACRONYMS:
        return [upper]

    # 1. Delimited names (split on _, -, .)
    if "_" in name or "-" in name or "." in name:
        parts = re.split(r"[_\-\.]+", name)
        tokens = []
        for part in parts:
            if not part:
                continue
            p_upper = part.upper()
            if p_upper in ACRONYMS:
                tokens.append(p_upper)
            elif part.isupper() and len(part) > 2:
                tokens.extend(split_tokens(part))
            else:
                tokens.append(part.title())
        return tokens

    # 2. CamelCase / PascalCase split
    camel = re.findall(r"[A-Z]?[a-z]+|[A-Z]+(?=[A-Z][a-z]|\d|\W|$)|\d+|[A-Z]+", name)
    if len(camel) > 1:
        tokens = []
        for part in camel:
            p_upper = part.upper()
            if p_upper in ACRONYMS:
                tokens.append(p_upper)
            else:
                tokens.append(part.title())
        # Drop trailing solo plural suffix token (e.g. 'Employees' → ['Employee','S'] → ['Employee'])
        if len(tokens) > 1 and tokens[-1].upper() in ('S', 'Es'):
            tokens = tokens[:-1]
        return tokens

    # 3. Hungarian prefix strip (bStr, iCount, nTotal, etc.)
    hungarian = re.match(r"^(str|int|flt|dbl|bln|chr|lng|i|n|b|d|f|s)([A-Z]\w+)$", name)
    if hungarian:
        return split_tokens(hungarian.group(2))

    # 4. Greedy longest-match decompounding of all-uppercase run-together words
    tokens: List[str] = []
    idx = 0
    n = len(upper)
    while idx < n:
        matched = False
        # Direct acronym check first
        for vocab in DOMAIN_VOCAB:
            if upper[idx:].startswith(vocab):
                next_idx = idx + len(vocab)
                # Avoid sub-word match (e.g., "OR" inside "ORDER")
                if next_idx == n or not upper[next_idx].isalpha():
                    tokens.append(vocab.title())
                    idx = next_idx
                    matched = True
                    break
                elif not upper[next_idx].islower():
                    tokens.append(vocab.title())
                    idx = next_idx
                    matched = True
                    break
        if not matched:
            # Take remaining as one token
            tokens.append(upper[idx:].title())
            break
    # Remove trailing single-character tokens that are just plural suffixes (e.g. 'S')
    if tokens and len(tokens) > 1 and tokens[-1].upper() in ('S', 'ES'):
        tokens = tokens[:-1]
    return tokens or [name.title()]


def readable_label(tokens: List[str]) -> str:
    """Joins tokens into a readable human-readable phrase."""
    return " ".join(tokens)


def _singularise(word: str) -> str:
    """
    Convert common English plural words to their singular form.
    Handles the most frequent DB table-name plurals without over-stripping.
    """
    w = word.strip()
    if not w:
        return w
    # Irregular plurals
    irregulars = {
        "people": "person", "men": "man", "women": "woman",
        "children": "child", "teeth": "tooth", "feet": "foot",
        "geese": "goose", "mice": "mouse",
        "statuses": "status", "addresses": "address",
        "indices": "index", "matrices": "matrix",
        "analyses": "analysis", "bases": "basis",
        "categories": "category", "companies": "company",
        "countries": "country", "policies": "policy",
        "currencies": "currency", "frequencies": "frequency",
        "quantities": "quantity", "activities": "activity",
        "deliveries": "delivery", "entries": "entry",
        "libraries": "library", "queries": "query",
        "utilities": "utility", "faculties": "faculty",
    }
    low = w.lower()
    if low in irregulars:
        # Preserve original capitalisation style
        sing = irregulars[low]
        return sing.capitalize() if w[0].isupper() else sing

    # Rules (longest suffix first)
    rules = [
        (r'(?i)sses$', 'ss'),       # classes → class
        (r'(?i)xes$', 'x'),         # boxes → box
        (r'(?i)zes$', 'z'),         # buzzes → buzz
        (r'(?i)ches$', 'ch'),       # branches → branch
        (r'(?i)shes$', 'sh'),       # wishes → wish
        (r'(?i)([^aeiou])ies$', r'\1y'),  # babies → baby
        (r'(?i)([aeiou])ies$', r'\1ie'), # ties → tie (don't change)
        (r'(?i)([^s])s$', r'\1'),  # cats → cat (safe general rule)
    ]
    for pattern, repl in rules:
        result, n = re.subn(pattern, repl, w)
        if n:
            return result
    return w


# ── LAYER 4: SCHEMA-WIDE DOMAIN DETECTOR ─────────────────────────────────────
DOMAIN_SIGNALS: Dict[str, List[str]] = {
    "Healthcare":  ["PATIENT", "DOCTOR", "PHYSICIAN", "DIAGNOSIS", "PRESCRIPTION",
                    "MEDICINE", "WARD", "CLINIC", "HOSPITAL", "MRN", "IPD", "OPD"],
    "Education":   ["STUDENT", "TEACHER", "COURSE", "ENROLLMENT", "EXAM", "GRADE",
                    "ATTENDANCE", "SEMESTER", "CURRICULUM", "SYLLABUS", "CLASSROOM"],
    "E-Commerce":  ["PRODUCT", "ORDER", "CART", "PAYMENT", "SHIPMENT", "INVENTORY",
                    "SKU", "CUSTOMER", "VENDOR", "REFUND", "REVIEW", "WISHLIST"],
    "HR/Payroll":  ["EMPLOYEE", "PAYROLL", "SALARY", "LEAVE", "TIMESHEET", "APPRAISAL",
                    "DESIGNATION", "ATTENDANCE", "SHIFT", "BONUS", "DEDUCTION"],
    "Banking":     ["ACCOUNT", "LEDGER", "LOAN", "MORTGAGE", "INTEREST", "BRANCH",
                    "BENEFICIARY", "TRANSFER", "DEPOSIT", "WITHDRAWAL", "STATEMENT"],
    "Logistics":   ["SHIPMENT", "CARRIER", "TRACKING", "DELIVERY", "WAREHOUSE",
                    "CONSIGNMENT", "BOL", "AWB", "LR", "VEHICLE", "ROUTE"],
    "Toll/Transport": ["VEHICLE", "TOLL", "LANE", "PLAZA", "RFID", "FASTAG",
                       "ENTRY", "EXIT", "AXLE", "ANPR", "ETC", "TRANSPONDER"],
    "Telecom/IoT": ["SUBSCRIBER", "MSISDN", "IMEI", "CELL", "SIGNAL", "SENSOR",
                    "READING", "DEVICE", "SIM", "NETWORK", "PLAN"],
    "Real Estate": ["PROPERTY", "UNIT", "TENANT", "LEASE", "RENT", "LANDLORD",
                    "FLAT", "APARTMENT", "BUILDING", "FLOOR", "MAINTENANCE"],
    "Enterprise":  ["USER", "ROLE", "PERMISSION", "AUDIT", "CONFIGURATION",
                    "ORGANIZATION", "TENANT", "NOTIFICATION", "DOCUMENT"],
}


def detect_domain(all_table_names: List[str]) -> str:
    """
    Scores each domain against table name tokens across the whole schema.
    Returns the most probable domain label (or 'Enterprise' as default).
    """
    scores: Counter = Counter()
    all_words = set()
    for tbl in all_table_names:
        toks = split_tokens(tbl)
        all_words.update(t.upper() for t in toks)
        # Also add the raw name segments
        for seg in re.split(r"[_\-\.]", tbl.upper()):
            all_words.add(seg)

    for domain, signals in DOMAIN_SIGNALS.items():
        for signal in signals:
            if signal in all_words:
                scores[domain] += 1

    if not scores:
        return "Enterprise"
    top_domain, top_score = scores.most_common(1)[0]
    # Need at least 2 signal hits to declare a domain
    return top_domain if top_score >= 2 else "Enterprise"


# ── LAYER 4: TABLE CLASSIFIER ─────────────────────────────────────────────────
class TableClass:
    AUDIT       = "Audit/History"
    JUNCTION    = "Junction/Association"
    LOOKUP      = "Reference/Lookup"
    CONFIG      = "Configuration"
    TRANSACTION = "Transaction/Event"
    MASTER      = "Master/Entity"
    STAGING     = "Staging/ETL"
    REPORT      = "Reporting/Aggregate"
    SECURITY    = "Security/Auth"
    ARCHIVE     = "Archive"
    UNKNOWN     = "Unknown"


def classify_table(
    table_name: str,
    columns: List[dict],
    all_fk_columns: int,
) -> str:
    """
    Classifies the structural archetype of a table using its name tokens,
    column profile, and FK ratio.
    """
    upper = table_name.upper()
    words_upper = {t.upper() for t in split_tokens(table_name)}
    col_names_upper = {c.get("name", "").upper() for c in columns}
    n_cols = len(columns)

    # ── Staging / ETL
    if any(upper.startswith(p) for p in ("STG_", "STAGE_", "STAGING_", "STG", "TEMP_", "TMP_")):
        return TableClass.STAGING

    # ── Archive
    if any(k in upper for k in ("_ARCHIVE", "ARCHIVE_", "_ARCH", "ARCH_")):
        return TableClass.ARCHIVE

    # ── Audit / History / Log
    audit_keywords = {"LOG", "AUDIT", "HISTORY", "HIST", "TRAIL", "TRACK", "CHANGE"}
    if words_upper & audit_keywords or any(upper.endswith(s) for s in ("_LOG", "_AUDIT", "_HISTORY", "_HIST", "_TRAIL")):
        return TableClass.AUDIT

    # ── Security / Auth
    sec_keywords = {"USER", "ROLE", "PERMISSION", "PRIVILEGE", "AUTH", "TOKEN", "SESSION", "SECRET", "CREDENTIAL"}
    if len(words_upper & sec_keywords) >= 1 and n_cols <= 12:
        return TableClass.SECURITY

    # ── Configuration
    config_keywords = {"CONFIG", "CONFIGURATION", "SETTING", "PREFERENCE", "PARAMETER", "PROPERTY"}
    if words_upper & config_keywords:
        return TableClass.CONFIG

    # ── Reporting / Aggregate (summary/report tables usually have many numeric cols)
    report_keywords = {"REPORT", "SUMMARY", "AGGREGATE", "STAT", "STATS", "DASHBOARD", "METRIC"}
    if words_upper & report_keywords:
        return TableClass.REPORT

    # ── Reference / Lookup
    lookup_suffixes = ("_TYPE", "_TYPES", "_CATEGORY", "_CATEGORIES", "_STATUS", "_STATUSES",
                       "_CODE", "_CODES", "_MASTER", "_LOOKUP", "_REF", "_REFERENCE", "_ENUM")
    lookup_prefixes = ("REF_", "LOOKUP_", "MST_", "LKP_", "MASTER_", "TYP_")
    is_lookup_name = (
        any(upper.endswith(s) for s in lookup_suffixes)
        or any(upper.startswith(p) for p in lookup_prefixes)
    )
    # Small tables with code+name+desc pattern are lookups
    # But if the table has outgoing FKs to other tables it's a master entity, not a lookup
    has_outgoing_fk = any(c.get("fk_target") and not c.get("is_pk") for c in columns)
    is_lookup_cols = (
        n_cols <= 6
        and not has_outgoing_fk
        and any("CODE" in c or "_CD" in c for c in col_names_upper)
        and any("NAME" in c or "DESC" in c or "DESCR" in c for c in col_names_upper)
    )
    if is_lookup_name or is_lookup_cols:
        return TableClass.LOOKUP

    # ── Junction / Association
    # Only count columns with CONFIRMED fk_target set by the DB inspector;
    # do NOT use _ID suffix heuristic here — that creates false positives on
    # transaction tables that naturally have many *_ID reference columns.
    confirmed_fk_count = sum(
        1 for c in columns
        if c.get("fk_target")
        and not c.get("is_pk", False)
    )
    junction_name_patterns = ("_MAP", "_MAPPING", "_JUNCTION", "_ASSOC", "_LINK", "_REL",
                               "_ITEMS", "_DETAILS", "_ROLES", "_PERMISSIONS")
    is_junction_name = any(upper.endswith(p) for p in junction_name_patterns)
    # A true junction: name pattern OR (2+ confirmed FKs and very few non-FK columns)
    non_fk_cols = n_cols - confirmed_fk_count
    if is_junction_name or (confirmed_fk_count >= 2 and non_fk_cols <= 4):
        return TableClass.JUNCTION

    # ── Transaction / Event
    txn_keywords = {
        "TRANSACTION", "PAYMENT", "ORDER", "ATTENDANCE", "APPOINTMENT", "ADMISSION",
        "DISCHARGE", "ENROLLMENT", "PRESCRIPTION", "INVOICE", "SHIPMENT", "EXAM",
        "VISIT", "SURGERY", "TIMESHEET", "TICKET", "INCIDENT", "REQUEST", "BOOKING",
        "RESERVATION", "DISPATCH", "DELIVERY", "COLLECTION", "TOLL",
        "PAYROLL", "PAYSLIP", "SALARY", "LEDGER", "JOURNAL", "RECEIPT",
        "CLAIM", "REFUND", "WITHDRAWAL", "DEPOSIT", "TRANSFER",
    }
    if words_upper & txn_keywords:
        return TableClass.TRANSACTION

    return TableClass.MASTER


# ── TABLE PURPOSE GENERATOR ───────────────────────────────────────────────────
def _strip_structural_tokens(words: List[str], extra: Set[str] = None) -> str:
    """Remove structural noise tokens and join remaining words."""
    noise = {"TBL", "T", "MASTER", "MST", "STG", "STAGE", "TEMP", "TMP",
             "LKP", "LOOKUP", "REF", "LOG", "AUDIT", "HISTORY", "HIST",
             "ARCHIVE", "ARCH", "MAP", "MAPPING", "REL", "ASSOC", "LINK"}
    if extra:
        noise |= extra
    cleaned = [w for w in words if w.upper() not in noise and len(w) > 0]
    return " ".join(cleaned).strip()


def infer_table_purpose(
    table_name: str,
    columns: Optional[List[dict]] = None,
    existing_comment: Optional[str] = None,
    domain: str = "Enterprise",
    table_class: str = TableClass.MASTER,
) -> str:
    """
    Generates a precise, context-aware business purpose sentence for a table.
    """
    if existing_comment and existing_comment.strip():
        return existing_comment.strip()

    columns = columns or []
    words = split_tokens(table_name)
    entity = _strip_structural_tokens(words).strip()
    entity_lower = entity.lower() if entity else table_name.lower()

    if table_class == TableClass.AUDIT:
        # Strip audit-structural tokens AND the table's own name token so we get a clean subject
        audit_noise = {"LOG", "LOGS", "AUDIT", "HISTORY", "HIST", "TRAIL", "TRACK", "CHANGE"}
        core_words = [w for w in words if w.upper() not in audit_noise]
        core = " ".join(core_words).strip()
        subject = core if core else "the system"
        return (
            f"Audit trail and chronological change history for {subject.lower()}. "
            f"Records all insert, update, and delete operations with timestamps and user attribution."
        )

    if table_class == TableClass.ARCHIVE:
        core = _strip_structural_tokens(words, {"ARCHIVE", "ARCH"})
        return (
            f"Long-term archive store for aged or inactive {core.lower() or entity_lower} records. "
            f"Retains historical data removed from the primary table to maintain performance."
        )

    if table_class == TableClass.STAGING:
        core = _strip_structural_tokens(words, {"STG", "STAGE", "STAGING", "TEMP", "TMP"})
        return (
            f"Staging/ETL landing zone for raw {core.lower() or entity_lower} data before transformation "
            f"and loading into the target production tables."
        )

    if table_class == TableClass.JUNCTION:
        # Try to identify the two entities being linked
        fk_targets = [c.get("fk_target", "") for c in columns if c.get("fk_target")]
        if len(fk_targets) >= 2:
            e1 = _strip_structural_tokens(split_tokens(fk_targets[0].split(".")[0]))
            e2 = _strip_structural_tokens(split_tokens(fk_targets[1].split(".")[0]))
            return (
                f"Association table implementing a many-to-many relationship between "
                f"{e1.lower()} and {e2.lower()}. Each row links one {e1.lower()} record "
                f"to one {e2.lower()} record."
            )
        else:
            parts = [w for w in words if w.upper() not in {"MAP", "MAPPING", "JUNCTION", "ASSOC", "LINK", "REL"}]
            mid = len(parts) // 2
            e1 = " ".join(parts[:mid]) if mid > 0 else entity
            e2 = " ".join(parts[mid:]) if mid < len(parts) else entity
            return (
                f"Cross-reference junction table linking {e1.lower()} to {e2.lower()} "
                f"in a many-to-many relationship."
            )

    if table_class == TableClass.LOOKUP:
        # Strip lookup-structural tokens but keep domain-descriptive words
        lookup_noise = {"TYPE", "TYPES", "CATEGORY", "CATEGORIES", "STATUS", "STATUSES",
                        "CODE", "CODES", "LOOKUP", "REF", "REFERENCE", "MST", "MASTER", "LKP", "ENUM"}
        core_words = [w for w in words if w.upper() not in lookup_noise]
        core = " ".join(core_words).strip() or entity_lower
        return (
            f"Reference lookup catalog defining standardised {core.lower()} "
            f"codes, types, or classification values used across the application."
        )

    if table_class == TableClass.CONFIG:
        core = _strip_structural_tokens(words, {"CONFIG", "CONFIGURATION", "SETTING", "PREFERENCE", "PARAMETER"})
        return (
            f"Application configuration and settings store for {core.lower() or entity_lower}. "
            f"Holds key-value pairs or structured configuration parameters that control system behaviour."
        )

    if table_class == TableClass.SECURITY:
        if "USER" in {w.upper() for w in words}:
            return (
                "Central user account registry. Stores authentication credentials, profile details, "
                "and account status for all system users."
            )
        if "ROLE" in {w.upper() for w in words}:
            return (
                "Defines authorisation roles used in the role-based access control (RBAC) model. "
                "Each role groups a set of permissions that can be assigned to users."
            )
        if "PERMISSION" in {w.upper() for w in words} or "PRIVILEGE" in {w.upper() for w in words}:
            return (
                "Granular permission or privilege definitions. Each row specifies a distinct "
                "action or resource access right that can be granted via roles."
            )
        return (
            f"Security and access control table managing {entity_lower} authentication "
            f"and authorisation data."
        )

    if table_class == TableClass.REPORT:
        return (
            f"Pre-aggregated reporting or analytical summary table for {entity_lower}. "
            f"Provides fast read access for dashboards and reports without hitting transactional tables."
        )

    if table_class == TableClass.TRANSACTION:
        # Domain-aware transaction descriptions
        domain_txn_hints = {
            "Healthcare":     "clinical events and patient interactions",
            "Education":      "academic events and student interactions",
            "E-Commerce":     "commercial transactions and customer activities",
            "HR/Payroll":     "workforce events and employee activities",
            "Banking":        "financial transactions and account movements",
            "Logistics":      "logistics and supply-chain events",
            "Toll/Transport": "toll collection events and vehicle passage records",
            "Telecom/IoT":    "network events and device interactions",
        }
        context = domain_txn_hints.get(domain, "business events and operational activities")
        return (
            f"Transactional event table recording individual {entity_lower} {context}. "
            f"Each row represents a discrete, time-stamped business event with full state capture."
        )

    # ── MASTER / ENTITY (default)
    domain_entity_hints = {
        "Healthcare":     "clinical operations and patient care",
        "Education":      "academic administration and student services",
        "E-Commerce":     "e-commerce operations and order fulfilment",
        "HR/Payroll":     "human resources management and workforce administration",
        "Banking":        "banking operations and financial services",
        "Logistics":      "supply-chain and logistics management",
        "Toll/Transport": "toll collection and traffic management",
        "Telecom/IoT":    "telecommunications and IoT operations",
        "Real Estate":    "property and lease management",
    }
    context = domain_entity_hints.get(domain, "enterprise operations")
    # Determine if plural → single entity description
    entity_singular = _singularise(entity) if entity else entity
    return (
        f"Core master record store maintaining authoritative {entity_singular.lower()} profiles "
        f"for {context}. Each row represents a unique {entity_singular.lower()} entity."
    )


# ── LAYER 5: COLUMN INFERENCE ENGINE ─────────────────────────────────────────
def infer_column_purpose(
    table_name: str,
    col_name: str,
    data_type: str,
    is_pk: bool,
    fk_target: Optional[str] = None,
    existing_comment: Optional[str] = None,
    table_class: str = TableClass.MASTER,
    domain: str = "Enterprise",
    all_col_names_in_table: Optional[List[str]] = None,
) -> str:
    """
    Infers a precise, context-aware business description for a column using:
      - name token analysis (acronyms, morphological decomposition)
      - SQL data type (resolves ambiguity: CHAR(1) → flag, INT ending _ID → FK ref)
      - table class and domain context
      - sibling column awareness (e.g., lat + long → coordinates pair)
      - 30+ specialized column inference rules
    """
    if existing_comment and existing_comment.strip():
        return existing_comment.strip()

    raw_upper = col_name.strip().upper()
    canon_type = normalize_sql_type(data_type)
    tbl_words = split_tokens(table_name)
    table_entity = _strip_structural_tokens(tbl_words).strip()

    # ── Rule 0: Direct acronym match ─────────────────────────────────────────
    if raw_upper in ACRONYMS and ACRONYMS[raw_upper] not in ("amount", "balance", "quantity",
                                                               "number", "count", "code"):
        desc = ACRONYMS[raw_upper]
        if is_pk:
            return f"Primary key — {desc}."
        return desc + ("." if not desc.endswith(".") else "")

    # ── Rule 1: Primary Key ───────────────────────────────────────────────────
    if is_pk:
        entity = table_entity or _strip_structural_tokens(split_tokens(table_name)) or table_name
        # Fallback: use a generic "record" label if the full table name is structural noise
        entity_s = _singularise(entity) if entity else entity
        entity_display = entity_s.lower() if entity_s else "record"
        if _is_type(canon_type, "uuid"):
            return f"Primary key — Universally Unique Identifier (UUID) uniquely identifying each {entity_display}."
        return f"Primary key — uniquely identifies each {entity_display} record."

    # ── Rule 2: Foreign Key ───────────────────────────────────────────────────
    if fk_target:
        ref_parts = fk_target.split(".")
        ref_table = ref_parts[0]
        ref_col   = ref_parts[1] if len(ref_parts) > 1 else "id"
        ref_words = split_tokens(ref_table)
        ref_entity = _strip_structural_tokens(ref_words)
        ref_s = _singularise(ref_entity) if ref_entity else ref_entity
        tbl_s = _singularise(table_entity) if table_entity else table_entity
        return (
            f"Foreign key referencing {ref_s} ({fk_target}). "
            f"Links this {tbl_s.lower() or 'record'} to its associated {ref_s.lower()}."
        )

    # Decompose the column name into readable tokens
    words = split_tokens(col_name)
    words_upper = [w.upper() for w in words]
    label = readable_label(words)
    label_lower = label.lower()

    # ── Rule 3: Boolean / Flag columns ───────────────────────────────────────
    flag_prefixes = ("IS_", "HAS_", "CAN_", "ALLOW_", "ENABLE_", "DISABLE_", "USE_", "SHOW_", "HIDE_")
    flag_suffixes = ("_FLAG", "_FLG", "_IND", "_INDIC", "_BOOL", "_BIT", "_YN", "_YN_FLG")
    is_flag_name = (
        any(raw_upper.startswith(p) for p in flag_prefixes)
        or any(raw_upper.endswith(s) for s in flag_suffixes)
        or (canon_type in ("BOOLEAN", "SMALLINT") and len(words) <= 3)
        or raw_upper in ("ACTIVE", "ENABLED", "VISIBLE", "DELETED", "ARCHIVED")
    )
    if is_flag_name:
        noise = {"IS", "HAS", "CAN", "ALLOW", "ENABLE", "DISABLE", "USE", "SHOW", "HIDE",
                 "FLAG", "FLG", "IND", "INDIC", "BOOL", "BIT", "YN"}
        topic_words = [w for w in words if w.upper() not in noise]
        topic = " ".join(topic_words).lower() or label_lower
        return f"Boolean flag indicating whether {topic} applies (1/true = yes, 0/false = no)."

    # ── Rule 4: Temporal columns ──────────────────────────────────────────────
    date_tokens = {"DATE", "TIME", "TIMESTAMP", "AT", "DATETIME", "DT", "DTM", "TS", "ON"}
    date_suffixes_raw = ("_DATE", "_TIME", "_AT", "_TIMESTAMP", "_DT", "_DTM", "_TS", "_ON")
    is_temporal = (
        _is_type(canon_type, "date")
        or any(raw_upper.endswith(s) for s in date_suffixes_raw)
        or bool(set(words_upper) & date_tokens)
    )
    if is_temporal:
        noise = {"DATE", "TIME", "TIMESTAMP", "AT", "DATETIME", "DT", "DTM", "TS", "ON"}
        topic_words = [w for w in words if w.upper() not in noise]
        topic = " ".join(topic_words).lower()

        # Specialised temporal semantics
        _te = _singularise(table_entity).lower() if table_entity else 'record'
        if any(k in raw_upper for k in ("CREATED", "CREATE", "CRT", "CTIME", "INSERT", "CREATEDAT", "CREATEDON")):
            return f"Timestamp recording when the {_te} was first created."
        if any(k in raw_upper for k in ("UPDATED", "MODIFIED", "MOD", "MTIME", "LAST", "UPDATEDAT", "MODIFIEDAT", "MODIFIEDON", "LASTUPDATED")):
            return f"Timestamp of the most recent modification to this {_te}."
        if any(k in raw_upper for k in ("DELETED", "REMOVED", "SOFT_DEL", "DELETEDAT")):
            return f"Soft-delete timestamp; when set, the record is treated as logically deleted."
        if any(k in raw_upper for k in ("EXPIRY", "EXPIRE", "EXPIRATION", "VALID_TO", "END_DATE", "VALID_UNTIL")):
            return f"Expiry or validity end date after which {topic or label_lower} is no longer active."
        if any(k in raw_upper for k in ("START", "FROM", "BEGIN", "VALID_FROM", "EFFECTIVE")):
            return f"Effective start date or time from which {topic or label_lower} becomes active."
        if any(k in raw_upper for k in ("BIRTH", "DOB")):
            return "Date of birth of the individual."
        if any(k in raw_upper for k in ("JOIN", "HIRE", "ENROLL", "ADMIT", "DOJ")):
            return f"Date when the {table_entity.lower() or 'subject'} joined, was enrolled, or admitted."
        if any(k in raw_upper for k in ("DELIVERED", "DELIVEREDAT", "DELIVERY_AT", "DISPATCH", "DISPATCHED", "SHIPPED", "SHIPPEDAT")):
            return f"Timestamp recording when the {table_entity.lower() or 'item'} was delivered or dispatched."
        if any(k in raw_upper for k in ("DISCHARGE", "RESIGN", "RETIRE", "TERMINATION")):
            return f"Date when the {table_entity.lower() or 'subject'} was discharged, resigned, or exited."

        if topic:
            return f"Date and time recording when {topic} occurred or is scheduled."
        return f"Timestamp associated with this {table_entity.lower() or 'record'}."

    # ── Rule 5: Monetary / Financial amounts ──────────────────────────────────
    # HR/Finance acronym tokens that combine with Amount get expanded first
    _HR_D_TOKENS = {"TDS": "Tax Deducted at Source (TDS)", "PF": "Provident Fund (EPF)",
                    "ESI": "Employee State Insurance (ESI)", "NPS": "National Pension Scheme (NPS)",
                    "EPF": "Employees Provident Fund (EPF)", "ESIC": "Employee State Insurance (ESIC)",
                    "LWF": "Labour Welfare Fund (LWF)"}
    _hr_d_hit = next((t for t in words_upper if t in _HR_D_TOKENS), None)
    if _hr_d_hit and any(t in words_upper for t in ("AMOUNT", "AMT")):
        return f"{_HR_D_TOKENS[_hr_d_hit]} contribution deducted from the gross salary."

    financial_tokens = {"AMOUNT", "AMT", "PRICE", "FEE", "COST", "SALARY", "SAL",
                        "BALANCE", "BAL", "DISCOUNT", "TAX", "VAT", "GST", "TOTAL", "TOT",
                        "SUBTOTAL", "PENALTY", "INTEREST", "COMMISSION", "BONUS",
                        "PREMIUM", "REVENUE", "REFUND", "CHARGE", "BILLING"}
    currency_types = {"DECIMAL", "FLOAT", "DOUBLE", "MONEY"}
    is_financial = (
        bool(set(words_upper) & financial_tokens)
        or any(raw_upper.endswith(s) for s in ("_AMT", "_AMOUNT", "_PRICE", "_FEE", "_COST",
                                                "_SAL", "_BAL", "_BALANCE", "_TOTAL", "_TOT"))
    )
    if is_financial:
        curr_hint = ""
        if all_col_names_in_table:
            sibling_upper = [c.upper() for c in all_col_names_in_table]
            for c in sibling_upper:
                if "CURR" in c or "CCY" in c or "CURRENCY" in c:
                    curr_hint = " (currency defined in the companion currency column)"
                    break
        return f"Monetary value representing {label_lower}{curr_hint}."

    # ── Rule 6: Percentage / Rate ─────────────────────────────────────────────
    if any(t in words_upper for t in ("PERCENT", "PERCENTAGE", "PCT", "PERC", "RATE", "RATIO")):
        noise = {"PERCENT", "PERCENTAGE", "PCT", "PERC", "RATE", "RATIO"}
        topic_words = [w for w in words if w.upper() not in noise]
        topic = " ".join(topic_words).lower() or label_lower
        return f"Percentage or rate value expressing {topic}."

    # ── Rule 6b: Month / Year / Quarter / Period numeric columns ──────────────────────────
    _period_tokens = {"MONTH", "MON", "YEAR", "YR", "QUARTER", "QTR", "PERIOD"}
    if any(t in words_upper for t in _period_tokens):
        _noise6b = {"MONTH", "MON", "YEAR", "YR", "QUARTER", "QTR", "PERIOD"}
        _topic6b = " ".join(w for w in words if w.upper() not in _noise6b).lower() or table_entity.lower()
        if any(t in words_upper for t in ("MONTH", "MON")):
            return f"Calendar month number (1–12) of the {_topic6b} period."
        if any(t in words_upper for t in ("YEAR", "YR")):
            return f"Calendar year (e.g., 2024) of the {_topic6b} period."
        if any(t in words_upper for t in ("QUARTER", "QTR")):
            return f"Quarter number (1–4) of the {_topic6b} period."
        return f"Numeric period identifier for {_topic6b}."

    # ── Rule 7: Quantity / Count / Metric ─────────────────────────────────────
    count_tokens = {"COUNT", "CNT", "QUANTITY", "QTY", "UNITS", "HOURS", "DAYS",
                    "SCORE", "MARKS", "WEIGHT", "HEIGHT", "RANK", "RATING", "SEATS",
                    "CAPACITY", "THRESHOLD", "LIMIT", "MAX", "MIN", "AVG", "SUM",
                    "STOCK", "INVENTORY"}
    if bool(set(words_upper) & count_tokens) and _is_type(canon_type, "numeric"):
        return f"Numeric quantity or metric representing {label_lower}."

    # ── Rule 8: Status / State / Stage / Workflow ─────────────────────────────
    status_tokens = {"STATUS", "STATE", "STAGE", "PHASE", "LIFECYCLE", "STEP"}
    status_suffixes = ("_STATUS", "_STATE", "_STAGE", "_PHASE",
                       "_STS", "_LIFECYCLE", "_STEP")
    is_status = bool(set(words_upper) & status_tokens) or any(raw_upper.endswith(s) for s in status_suffixes)
    if is_status:
        noise = {"STATUS", "STATE", "STAGE", "PHASE", "LIFECYCLE", "STEP", "STS", "CD"}
        topic_words = [w for w in words if w.upper() not in noise]
        topic = " ".join(topic_words).lower() or table_entity.lower()
        return (
            f"Current lifecycle status or workflow stage of {topic} "
            f"(e.g., pending, active, completed, cancelled)."
        )

    # ── Rule 9: Type / Category / Classification ──────────────────────────────
    class_tokens = {"TYPE", "CATEGORY", "KIND", "CLASS", "CLASSIFICATION", "GROUP",
                    "SEGMENT", "TIER", "LEVEL"}
    class_suffixes = ("_TYPE", "_TYP", "_CAT", "_CATEGORY", "_CLASS", "_KIND",
                      "_GROUP", "_GRP", "_SEGMENT", "_SEG", "_TIER", "_LEVEL")
    is_class = bool(set(words_upper) & class_tokens) or any(raw_upper.endswith(s) for s in class_suffixes)
    has_name_token = bool(set(words_upper) & {"NAME", "NM", "NME", "TITLE", "LABEL"})
    if is_class and not has_name_token:
        noise = {"TYPE", "TYP", "CATEGORY", "CAT", "CLASS", "KIND", "GROUP",
                 "GRP", "SEGMENT", "SEG", "TIER", "LEVEL"}
        topic_words = [w for w in words if w.upper() not in noise]
        topic = " ".join(topic_words).lower() or label_lower
        return f"Classification type or category defining {topic}."

    # ── Rule 10: Contact — Email ──────────────────────────────────────────────
    if "EMAIL" in words_upper or "MAIL" in raw_upper:
        _te_s = _singularise(table_entity).lower() if table_entity else 'contact'
        return f"Email address used for {_te_s} communications."

    # ── Rule 11: Contact — Phone / Mobile ─────────────────────────────────────
    if any(t in words_upper for t in ("PHONE", "MOBILE", "CELL", "TEL", "FAX", "CONTACT_NO")):
        return f"Contact telephone or mobile number for the {_singularise(table_entity).lower() if table_entity else 'individual'}."

    # ── Rule 12: Address / Geographic ────────────────────────────────────────
    if any(t in words_upper for t in ("ADDRESS", "ADDR", "STREET", "LOCALITY", "SUBURB")):
        noise = {"ADDRESS", "ADDR"}
        topic_words = [w for w in words if w.upper() not in noise]
        topic = " ".join(topic_words).lower()
        # Specific well-known address types
        if "SHIPPING" in words_upper or "SHIP" in words_upper:
            return f"Shipping or delivery address where the order/item will be sent."
        if "BILLING" in words_upper or "BILL" in words_upper:
            return f"Billing address associated with the payment method."
        if "PERMANENT" in words_upper or "PERM" in words_upper:
            return f"Permanent residential address of the {table_entity.lower() or 'person'}."
        if "CORRESPONDENCE" in words_upper or "CORR" in words_upper:
            return f"Correspondence or mailing address for communications."
        if "REGISTERED" in words_upper or "REG" in words_upper:
            return f"Registered address (legal or official) of the entity."
        return f"Physical or postal street address ({topic or label_lower})."
    if any(t in words_upper for t in ("CITY", "TOWN", "DISTRICT", "MUNICIPALITY")):
        return f"City or town component of the geographical address."
    if "COUNTRY" in words_upper:
        return f"Country component of the address, typically as ISO 3166 code or full name."
    if any(t in words_upper for t in ("PINCODE", "ZIPCODE", "ZIP", "POSTCODE", "POSTAL")):
        return f"Postal code or ZIP code for the address."
    if any(t in words_upper for t in ("REGION", "RGN", "ZONE", "AREA", "TERRITORY")):
        return f"Geographic region, zone, or territory classification."
    if "LATITUDE" in words_upper or (raw_upper in ("LAT", "LATI")):
        return f"Geographic latitude coordinate (decimal degrees, WGS-84)."
    if "LONGITUDE" in words_upper or (raw_upper in ("LNG", "LON", "LONG")):
        return f"Geographic longitude coordinate (decimal degrees, WGS-84)."

    # ── Rule 13: Name / Title fields ─────────────────────────────────────────
    if any(t in words_upper for t in ("NAME", "NM", "NME", "TITLE", "LABEL", "CAPTION", "HEADING")):
        noise = {"NAME", "NM", "NME", "TITLE", "LABEL", "CAPTION", "HEADING"}
        prefix_words = [w for w in words if w.upper() not in noise]
        context = " ".join(prefix_words).lower()
        # Special cases for well-known prefix combinations
        _te_sing = _singularise(table_entity).lower() if table_entity else 'person'
        if "FULL" in words_upper:
            return f"Full name of the {_te_sing}."
        if "FIRST" in words_upper:
            return f"First (given) name of the {_te_sing}."
        if "LAST" in words_upper or "SURNAME" in words_upper:
            return f"Last name (surname) of the {_te_sing}."
        if "MIDDLE" in words_upper:
            return f"Middle name or initial of the {_te_sing}."
        if "DISPLAY" in words_upper:
            return f"Human-readable display name shown in the user interface."
        if context:
            return f"Display name or label for the {context}."
        return f"Display name or descriptive title for this {_singularise(table_entity).lower() if table_entity else 'record'}."

    # ── Rule 14: Description / Notes / Remarks ────────────────────────────────
    desc_tokens = {"DESCRIPTION", "DESC", "DESCR", "REMARKS", "REMARK", "COMMENT",
                   "COMMENTS", "NOTE", "NOTES", "DETAIL", "DETAILS", "INSTRUCTIONS",
                   "NARRATIVE", "SUMMARY", "TXT", "TEXT"}
    if bool(set(words_upper) & desc_tokens):
        noise = desc_tokens
        topic_words = [w for w in words if w.upper() not in noise]
        topic = " ".join(topic_words).lower() or table_entity.lower()
        return f"Free-text description, notes, or explanatory remarks for {topic}."

    # ── Rule 15: Code / Reference Number ─────────────────────────────────────
    if any(t in words_upper for t in ("CODE", "CD", "COD")):
        noise = {"CODE", "CD", "COD"}
        topic_words = [w for w in words if w.upper() not in noise]
        topic = " ".join(topic_words).lower() or label_lower
        # Type-aware: CHAR columns ending in _CD are almost always short fixed codes
        if _is_type(canon_type, "text") and len(col_name) <= 12:
            return f"Short fixed-length code identifying {topic}."
        return f"Standardised code or abbreviation identifying {topic}."

    if any(raw_upper.endswith(s) for s in ("_NO", "_NBR", "_NUM", "_NUMBER", "_REF")):
        noise = {"NO", "NBR", "NUM", "NUMBER", "REF"}
        topic_words = [w for w in words if w.upper() not in noise]
        topic = " ".join(topic_words).lower() or label_lower
        return f"Reference or registration number for {topic}."

    # ── Rule 16: Identifier / Reference (implicit _ID suffix) ────────────────
    if raw_upper.endswith("_ID") or (raw_upper.endswith("ID") and len(raw_upper) > 2):
        entity_words = [w for w in words if w.upper() != "ID"]
        entity_name = " ".join(entity_words).lower()
        return (
            f"Identifier referencing the associated {entity_name} record; "
            f"acts as a logical foreign key link."
        )

    # ── Rule 17: Sequence / Order ─────────────────────────────────────────────
    if any(t in words_upper for t in ("SEQ", "SEQUENCE", "ORDER", "SORT", "RANK", "IDX", "INDEX", "POSITION")):
        return f"Sequential order or sort position determining the display or processing rank of this {table_entity.lower() or 'record'}."

    # ── Rule 18: URL / Web Resource ──────────────────────────────────────────
    if any(t in words_upper for t in ("URL", "URI", "LINK", "ENDPOINT", "WEBSITE", "HREF", "REDIRECT")):
        return f"Web URL, endpoint, or hyperlink resource for {label_lower}."

    # ── Rule 19: File / Attachment ────────────────────────────────────────────
    if any(t in words_upper for t in ("FILE", "ATTACHMENT", "DOCUMENT", "IMAGE", "PHOTO", "AVATAR")):
        return f"Binary reference or file path for the attached {label_lower}."

    # ── Rule 20: Currency Code ────────────────────────────────────────────────
    if any(t in words_upper for t in ("CURRENCY", "CURR", "CCY")):
        return f"ISO 4217 currency code (e.g., USD, EUR, INR) for this transaction or value."

    # ── Rule 21: Language ────────────────────────────────────────────────────
    if any(t in words_upper for t in ("LANGUAGE", "LANG", "LOCALE")):
        return f"ISO 639 language code or locale identifier (e.g., en-US, fr-FR)."

    # ── Rule 22: IP Address ───────────────────────────────────────────────────
    if any(t in words_upper for t in ("IP", "IPADDRESS", "IPADDR", "REMOTE_IP")):
        return "IP address of the client or originating host."

    # ── Rule 23: Version / Revision ──────────────────────────────────────────
    if any(t in words_upper for t in ("VERSION", "VER", "REVISION", "REV", "ROWVERSION")):
        return f"Version or revision number used for optimistic concurrency control and change tracking."

    # ── Rule 24: Priority / Severity ─────────────────────────────────────────
    if any(t in words_upper for t in ("PRIORITY", "PRIO", "SEVERITY", "URGENCY", "IMPORTANCE")):
        return f"Priority or severity level controlling the processing order or escalation path."

    # ── Rule 25: Audit-context columns (created_by, updated_by) ───────────────
    CREATED_BY_PATTERNS = ("CREATED_BY", "CREATEDBY", "INSERTED_BY", "INSERTEDBY",
                           "ADDED_BY", "ADDEDBY", "CBY", "CRTD_BY", "CRT_BY", "CREATE_BY", "INS_BY")
    UPDATED_BY_PATTERNS = ("UPDATED_BY", "UPDATEDBY", "MODIFIED_BY", "MODIFIEDBY",
                           "CHANGED_BY", "CHANGEDBY", "MBY", "UPD_BY", "UPDTD_BY", "MOD_BY", "EDIT_BY")
    DELETED_BY_PATTERNS = ("DELETED_BY", "DELETEDBY", "REMOVED_BY", "REMOVEDBY", "DEL_BY", "DLTD_BY")
    APPROVED_BY_PATTERNS = ("APPROVED_BY", "APPROVEDBY", "VERIFIED_BY", "VERIFIEDBY",
                            "AUTHORIZED_BY", "AUTHORIZEDBY", "APPROVE_BY", "AUTH_BY")
    if any(k in raw_upper for k in CREATED_BY_PATTERNS):
        return "Username or user ID of the person who created this record."
    if any(k in raw_upper for k in UPDATED_BY_PATTERNS):
        return "Username or user ID of the person who last modified this record."
    if any(k in raw_upper for k in APPROVED_BY_PATTERNS):
        return "Username or user ID of the approver or authorising officer."
    if any(k in raw_upper for k in DELETED_BY_PATTERNS):
        return "Username or user ID of the person who soft-deleted this record."

    # ── Rule 26: Healthcare-specific ──────────────────────────────────────────
    if domain == "Healthcare":
        if any(t in words_upper for t in ("DOSAGE", "DOSE")):
            return "Prescribed medication dosage amount and unit."
        if any(t in words_upper for t in ("DIAGNOSIS", "DIAGNOS")):
            return "Clinical diagnosis description or ICD diagnostic code."
        if any(t in words_upper for t in ("ALLERGY", "ALLERGIES")):
            return "Recorded patient allergy or contraindication details."
        if any(t in words_upper for t in ("VITALS", "VITAL")):
            return "Patient vital sign measurements (BP, pulse, temperature, SpO2)."

    # ── Rule 27: Toll/Transport-specific ──────────────────────────────────────
    if domain == "Toll/Transport":
        if any(t in words_upper for t in ("AXLE", "AXLES")):
            return "Number of axles on the vehicle used to determine the toll fee category."
        if any(t in words_upper for t in ("LANE")):
            return "Toll collection lane identifier through which the vehicle passed."
        if any(t in words_upper for t in ("PLAZA")):
            return "Toll plaza or checkpoint identifier where the transaction occurred."
        if any(t in words_upper for t in ("RFID", "FASTAG", "TRANSPONDER", "ETC")):
            return "RFID transponder or FASTag tag identifier mounted on the vehicle."
        if any(t in words_upper for t in ("EXEMPTION", "CONCESSION")):
            return "Toll exemption or concession code applied to waive or reduce the fee."
        if any(t in words_upper for t in ("ANPR", "PLATE", "NUMBERPLATE")):
            return "Automatic Number Plate Recognition (ANPR) captured plate number."

    # ── Rule 28: Reason / Justification ──────────────────────────────────────
    if any(t in words_upper for t in ("REASON", "JUSTIFICATION", "CAUSE", "EXPLANATION")):
        return f"Reason or justification text explaining {label_lower}."

    # ── Rule 29: Source / Channel / Medium ───────────────────────────────────
    if any(t in words_upper for t in ("SOURCE", "SRC", "ORIGIN", "CHANNEL", "MEDIUM")):
        noise = {"SOURCE", "SRC", "ORIGIN", "CHANNEL", "MEDIUM"}
        topic_words = [w for w in words if w.upper() not in noise]
        topic = " ".join(topic_words).lower() or label_lower
        return f"Source system, channel, or medium through which {topic} was captured or initiated."

    # ── Rule 30: Audit table structural columns ───────────────────────────────
    if table_class == TableClass.AUDIT:
        if any(t in words_upper for t in ("OPERATION", "ACTION", "EVENT", "CHANGE_TYPE")):
            return "Type of DML operation recorded (INSERT, UPDATE, DELETE)."
        if any(t in words_upper for t in ("OLD", "BEFORE", "PREV", "PREVIOUS")):
            return "Previous column value before the change was applied."
        if any(t in words_upper for t in ("NEW", "AFTER", "CURRENT")):
            return "New column value after the change was applied."
        if any(t in words_upper for t in ("TABLE_NAME", "ENTITY", "OBJECT")):
            return "Name of the source table on which the audit event was recorded."

    # ── Final Fallback ────────────────────────────────────────────────────────
    # Use the cleaned label with domain and table context for a meaningful fallback
    if label_lower and label_lower != col_name.lower():
        return f"{label} — {table_entity.lower() or 'record'} attribute ({canon_type.lower()})."
    return f"{label_lower.capitalize()} attribute recorded for this {table_entity.lower() or 'entity'}."


# ── LAYER 6: AI DOMAIN SYNTHESIZER ───────────────────────────────────────────
class AIDomainSynthesizer:
    """
    Optional AI enhancement layer (Gemini / OpenAI).
    Enriches low-confidence descriptions using LLM contextual understanding.
    Uses pure Python urllib (zero extra dependency).
    """

    def __init__(self, api_key: str, provider: str = "auto"):
        self.api_key = api_key.strip()
        if provider == "auto":
            self.provider = "gemini" if self.api_key.startswith("AIza") else "openai"
        else:
            self.provider = provider.lower()

    def enhance_schema(
        self,
        raw_schema: Dict[str, dict],
        current_purposes: Dict[str, str],
        current_cols: Dict[str, List[Tuple[str, str, str, bool]]],
    ) -> Tuple[Dict[str, List[Tuple[str, str, str, bool]]], Dict[str, str]]:
        prompt_data = {
            tbl: [c["name"] for c in meta.get("columns", [])]
            for tbl, meta in raw_schema.items()
        }
        system = (
            "You are an expert enterprise database architect and business analyst. "
            "You will receive a database schema (tables with column lists). "
            "Identify the business domain and return precise, professional business "
            "descriptions for every table and every column. "
            "Return ONLY a valid JSON object with this exact structure:\n"
            '{"tables":{"TABLE_NAME":"purpose"},'
            '"columns":{"TABLE_NAME":{"COLUMN_NAME":"purpose"}}}'
        )
        user = f"Schema:\n{json.dumps(prompt_data, indent=2)}"

        try:
            if self.provider == "gemini":
                result = self._call_gemini(system, user)
            else:
                result = self._call_openai(system, user)

            ai_tables = result.get("tables", {})
            ai_cols   = result.get("columns", {})

            new_purposes = {
                tbl: ai_tables.get(tbl, p) or p
                for tbl, p in current_purposes.items()
            }
            new_cols = {}
            for tbl, cols in current_cols.items():
                updated = []
                tbl_ai = ai_cols.get(tbl, {})
                for col_name, dtype, purpose, is_pk in cols:
                    ai_p = tbl_ai.get(col_name, "")
                    final = ai_p if (ai_p and len(ai_p) > 12) else purpose
                    updated.append((col_name, dtype, final, is_pk))
                new_cols[tbl] = updated

            return new_cols, new_purposes

        except Exception as exc:
            print(f"[Warning] AI enhancement skipped: {exc}. Using heuristic engine.")
            return current_cols, current_purposes

    def _call_gemini(self, system: str, content: str) -> dict:
        url = (
            "https://generativelanguage.googleapis.com/v1beta/models/"
            f"gemini-2.5-flash:generateContent?key={self.api_key}"
        )
        payload = {
            "contents": [{"parts": [{"text": f"{system}\n\n{content}"}]}],
            "generationConfig": {"responseMimeType": "application/json"},
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urllib.request.urlopen(req, timeout=45) as r:
            data = json.loads(r.read())
            return json.loads(data["candidates"][0]["content"]["parts"][0]["text"])

    def _call_openai(self, system: str, content: str) -> dict:
        payload = {
            "model": "gpt-4o-mini",
            "messages": [
                {"role": "system", "content": system},
                {"role": "user",   "content": content},
            ],
            "response_format": {"type": "json_object"},
        }
        req = urllib.request.Request(
            "https://api.openai.com/v1/chat/completions",
            data=json.dumps(payload).encode(),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}",
            },
        )
        with urllib.request.urlopen(req, timeout=45) as r:
            data = json.loads(r.read())
            return json.loads(data["choices"][0]["message"]["content"])


# ── MAIN SCHEMA LEARNER CONTROLLER ───────────────────────────────────────────
class SchemaLearner:
    """
    Coordinates all 6 layers of semantic inference to enrich a raw schema
    dictionary produced by db_inspector into human-readable descriptions.

    Returns:
        processed_schema  — Dict[table_name, List[(col_name, dtype, purpose, is_pk)]]
        table_purposes    — Dict[table_name, purpose_string]
    """

    def __init__(self, use_ai: bool = False, ai_api_key: Optional[str] = None):
        self.use_ai = use_ai
        self.ai_api_key = (
            ai_api_key
            or os.environ.get("GEMINI_API_KEY")
            or os.environ.get("OPENAI_API_KEY")
        )

    def enrich_schema(
        self,
        raw_schema: Dict[str, dict],
    ) -> Tuple[Dict[str, List[Tuple[str, str, str, bool]]], Dict[str, str]]:

        all_table_names = list(raw_schema.keys())

        # ── Layer 4a: Schema-wide domain detection ────────────────────────────
        domain = detect_domain(all_table_names)

        # ── Layer 4b: Pre-compute FK graph for junction detection ─────────────
        fk_graph: Dict[str, int] = {}
        for tbl_name, tbl_meta in raw_schema.items():
            fk_count = sum(
                1 for c in tbl_meta.get("columns", [])
                if c.get("fk_target") and not c.get("is_pk", False)
            )
            fk_graph[tbl_name] = fk_count

        processed_schema: Dict[str, List] = {}
        table_purposes: Dict[str, str] = {}

        for tbl_name, tbl_meta in raw_schema.items():
            tbl_cols = tbl_meta.get("columns", [])

            # ── Layer 4c: Classify table archetype ───────────────────────────
            tbl_class = classify_table(tbl_name, tbl_cols, fk_graph.get(tbl_name, 0))

            # ── Layer 4d: Infer table purpose ─────────────────────────────────
            tbl_purpose = infer_table_purpose(
                table_name=tbl_name,
                columns=tbl_cols,
                existing_comment=tbl_meta.get("purpose") or tbl_meta.get("comment"),
                domain=domain,
                table_class=tbl_class,
            )
            table_purposes[tbl_name] = tbl_purpose

            # ── Layer 5: Infer column purposes ────────────────────────────────
            all_col_names = [c.get("name", "") for c in tbl_cols]
            col_list: List[Tuple[str, str, str, bool]] = []

            for col in tbl_cols:
                col_name  = col.get("name", "")
                raw_dtype = col.get("type", "VARCHAR")
                is_pk     = bool(col.get("is_pk", False))
                fk_target = col.get("fk_target")
                comment   = col.get("comment") or col.get("description")

                purpose = infer_column_purpose(
                    table_name=tbl_name,
                    col_name=col_name,
                    data_type=raw_dtype,
                    is_pk=is_pk,
                    fk_target=fk_target,
                    existing_comment=comment,
                    table_class=tbl_class,
                    domain=domain,
                    all_col_names_in_table=all_col_names,
                )
                col_list.append((col_name, normalize_sql_type(raw_dtype), purpose, is_pk))

            processed_schema[tbl_name] = col_list

        # ── Layer 6: Optional AI enhancement ─────────────────────────────────
        if self.use_ai and self.ai_api_key:
            print("      -> Querying AI Domain Synthesizer for contextual enrichment...")
            synthesizer = AIDomainSynthesizer(api_key=self.ai_api_key)
            processed_schema, table_purposes = synthesizer.enhance_schema(
                raw_schema=raw_schema,
                current_purposes=table_purposes,
                current_cols=processed_schema,
            )

        return processed_schema, table_purposes
