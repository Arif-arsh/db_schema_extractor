"""
Universal Semantic Inference Engine for Any Database
---------------------------------------------------
Automatically learns and infers the purpose and responsibilities of database
tables and columns across ANY domain (School Management, Hospital/Healthcare,
E-Commerce, HR/Workforce, Banking/Finance, Logistics, or Custom Enterprise DBs).

Combines:
1. Native Database Metadata (Comments / DDL descriptions).
2. Universal Multi-Domain Morphological Lexicon & Decompounding (Dynamic token analysis).
3. Schema Structural Topology & Relationship Graph (Entity, Junction, Transaction, Lookup, Audit).
4. Cross-Industry Semantic Archetypes (Academic, Clinical, Retail, HR, Financial, Technical).
5. Optional AI/LLM Domain Synthesizer (Gemini / OpenAI / Ollama via zero-dependency REST).
"""

import re
import os
import json
import urllib.request
import urllib.error
from typing import Dict, List, Optional, Tuple, Any


# ── UNIVERSAL CROSS-DOMAIN ACRONYMS & IDENTIFIERS ────────────────────────────
UNIVERSAL_ACRONYMS = {
    # Technical & Enterprise Keys
    "ID": "Unique system identifier",
    "PK": "Primary Key",
    "FK": "Foreign Key",
    "UUID": "Universally Unique Identifier",
    "GUID": "Globally Unique Identifier",
    "REF": "Reference code or number",
    "CODE": "Unique reference or categorization code",
    "STATUS": "Current lifecycle status code or label",
    "STATE": "Current processing or operational state",
    "TYPE": "Classification type or category",
    "CATEGORY": "Classification category",
    "PRIORITY": "Priority level indicator",
    "URL": "Endpoint URL or web resource address",
    "URI": "Uniform Resource Identifier",
    "IP": "IP address from which request or action originated",
    "IPADDRESS": "IP address of the client/user",
    "JSON": "Structured JSON payload or configuration data",
    "XML": "Structured XML data document",
    "PWD": "Encrypted or hashed password",
    "PASSWORD": "Hashed user credentials (salted hash)",
    "SALT": "Cryptographic salt for password hashing",
    "TOKEN": "Authentication or session token",
    "API_KEY": "API access authentication key",

    # Audit & Tracking
    "CREATED_AT": "Timestamp when record was created",
    "UPDATED_AT": "Timestamp when record was last updated",
    "DELETED_AT": "Soft-delete timestamp",
    "CREATED_BY": "User identifier who created the record",
    "UPDATED_BY": "User identifier who last updated the record",
    "CBY": "Created by user ID",
    "CTIME": "Created timestamp",
    "MBY": "Last modified by user ID",
    "MTIME": "Last modified timestamp",
    "IS_ACTIVE": "Active status flag (1=active, 0=inactive)",
    "ISACTIVE": "Active status flag (1=active, 0=inactive)",
    "IS_DELETED": "Soft-deletion flag (1=deleted, 0=active)",

    # Demographics & Contact
    "DOB": "Date of birth",
    "GENDER": "Gender of the person",
    "SEX": "Biological sex classification",
    "BLOOD_GROUP": "Blood group type (e.g., A+, O-, B+)",
    "SSN": "Social Security Number",
    "TIN": "Taxpayer Identification Number",
    "PAN": "Permanent Account Number",
    "AADHAAR": "National unique identification number",
    "ZIP": "Postal / ZIP code",
    "PINCODE": "Postal PIN code",

    # School & Academic
    "ROLL_NO": "Student roll / registration number",
    "ROLL_NUMBER": "Student roll / registration number",
    "REG_NO": "Registration number",
    "GPA": "Grade Point Average",
    "CGPA": "Cumulative Grade Point Average",
    "CREDITS": "Course academic credit hours",
    "SEMESTER": "Academic semester term",

    # Hospital & Clinical
    "MRN": "Medical Record Number (unique patient hospital ID)",
    "ICD_CODE": "International Classification of Diseases diagnostic code",
    "BP": "Blood pressure reading (systolic/diastolic)",
    "HR": "Heart rate / pulse measurement",
    "SPO2": "Blood oxygen saturation percentage",
    "BMI": "Body Mass Index metric",
    "OPD": "Outpatient Department classification",
    "IPD": "Inpatient Department classification",
    "ICU": "Intensive Care Unit identifier",

    # E-Commerce & Retail
    "SKU": "Stock Keeping Unit product code",
    "UPC": "Universal Product Code barcode",
    "EAN": "International Article Number barcode",
    "ISBN": "International Standard Book Number",
    "QTY": "Quantity of units",
    "QUANTITY": "Count or number of units",
    "UOM": "Unit of Measure (e.g., kg, pcs, liters)",
    "MSRP": "Manufacturer's Suggested Retail Price",
    "TAX": "Applicable tax amount or percentage",
    "VAT": "Value Added Tax amount or rate",
    "GST": "Goods and Services Tax amount or rate",
    "DISCOUNT": "Discount reduction amount or percentage",
    "TOTAL": "Total calculated amount",
    "SUBTOTAL": "Subtotal amount before taxes and discounts",
    "AWB": "Air Waybill / shipment tracking number",
    "OTP": "One-Time Password for verification",
}

# ── BROAD MULTI-DOMAIN VOCABULARY FOR DECOMPOUNDING ──────────────────────────
# Used by the English morphological token scanner across any industry:
DOMAIN_WORDS = [
    # School / Academia
    "STUDENT", "STUDENTS", "TEACHER", "TEACHERS", "INSTRUCTOR", "PROFESSOR", "FACULTY",
    "COURSE", "COURSES", "SUBJECT", "SUBJECTS", "CLASS", "CLASSES", "CLASSROOM",
    "GRADE", "GRADES", "EXAM", "EXAMS", "EXAMINATION", "SEMESTER", "TERM", "YEAR",
    "ATTENDANCE", "ENROLLMENT", "ADMISSION", "TUITION", "FEE", "FEES", "SCHOLARSHIP",
    "SYLLABUS", "ASSIGNMENT", "SUBMISSION", "CURRICULUM", "DEGREE", "DIPLOMA", "MAJOR",
    "DEPARTMENT", "CAMPUS", "SECTION", "BATCH", "SESSION", "MARKS", "SCORE", "CREDIT",
    "LECTURE", "TIMETABLE", "SCHEDULE", "ALUMNI", "HOSTEL", "LIBRARY", "BOOK", "BORROW",

    # Hospital / Healthcare / Clinical
    "PATIENT", "PATIENTS", "DOCTOR", "DOCTORS", "PHYSICIAN", "NURSE", "STAFF",
    "APPOINTMENT", "APPOINTMENTS", "PRESCRIPTION", "MEDICINE", "MEDICATION", "DRUG",
    "DOSAGE", "DIAGNOSIS", "DISEASE", "CONDITION", "TREATMENT", "THERAPY", "SYMPTOM",
    "WARD", "BED", "ROOM", "CLINIC", "HOSPITAL", "AMBULANCE", "EMERGENCY",
    "ADMISSION", "DISCHARGE", "SURGERY", "OPERATION", "LAB", "TEST", "TESTS",
    "SPECIMEN", "SAMPLE", "RESULT", "VITALS", "PULSE", "BLOOD", "PRESSURE", "ALLERGY",
    "INSURANCE", "POLICY", "CLAIM", "COPAY", "VACCINE", "IMMUNIZATION", "TRIAGE",

    # E-Commerce / Retail / Inventory / Logistics
    "PRODUCT", "PRODUCTS", "ITEM", "ITEMS", "VARIANT", "VARIANTS", "BRAND", "BRANDS",
    "CATEGORY", "CATEGORIES", "CATALOG", "INVENTORY", "WAREHOUSE", "STOCK", "BIN",
    "SUPPLIER", "SUPPLIERS", "VENDOR", "CUSTOMER", "CUSTOMERS", "BUYER", "SELLER",
    "CART", "BASKET", "ORDER", "ORDERS", "ORDERITEM", "CHECKOUT", "PAYMENT", "PAYMENTS",
    "INVOICE", "RECEIPT", "DISCOUNT", "COUPON", "VOUCHER", "PROMO", "REFUND", "RETURN",
    "SHIPMENT", "SHIPPING", "CARRIER", "TRACKING", "DELIVERY", "COURIER", "PARCEL",
    "PACKAGE", "WEIGHT", "DIMENSION", "REVIEW", "REVIEWS", "RATING", "WISHLIST",

    # HR / Payroll / Workforce
    "EMPLOYEE", "EMPLOYEES", "WORKER", "STAFF", "DESIGNATION", "POSITION", "TITLE",
    "SALARY", "WAGE", "PAYROLL", "PAYSLIP", "COMPENSATION", "BONUS", "COMMISSION",
    "DEDUCTION", "ALLOWANCE", "APPRAISAL", "PERFORMANCE", "LEAVE", "VACATION",
    "HOLIDAY", "TIMESHEET", "CLOCKIN", "CLOCKOUT", "OVERTIME", "RESIGNATION",

    # Banking / Finance / Accounting
    "ACCOUNT", "ACCOUNTS", "CLIENT", "LEDGER", "JOURNAL", "BALANCE", "TRANSACTION",
    "TRANSFER", "DEPOSIT", "WITHDRAWAL", "LOAN", "MORTGAGE", "PRINCIPAL", "INTEREST",
    "RATE", "COLLATERAL", "INSTALLMENT", "EMI", "CARD", "DEBIT", "CREDIT",
    "CURRENCY", "EXCHANGE", "STATEMENT", "BENEFICIARY", "PAYEE", "BRANCH",

    # General Enterprise & Technical
    "USER", "USERS", "ACCOUNT", "ROLE", "ROLES", "GROUP", "GROUPS", "PERMISSION",
    "PERMISSIONS", "PRIVILEGE", "PROFILE", "TENANT", "ORGANIZATION", "COMPANY",
    "AUDIT", "HISTORY", "LOG", "LOGS", "TRACKING", "EVENT", "CONFIG", "CONFIGURATION",
    "SETTING", "SETTINGS", "PREFERENCE", "NOTIFICATION", "MESSAGE", "DOCUMENT",
    "FILE", "ATTACHMENT", "IMAGE", "PHOTO", "AVATAR", "COMMENT", "NOTE", "TAG",
    "MAPPING", "MAP", "LOOKUP", "STATUS", "STAGE", "TYPE", "METHOD", "CHANNEL",
    "FIRST", "LAST", "MIDDLE", "NAME", "TITLE", "DESCRIPTION", "SUMMARY", "DETAIL",
    "DETAILS", "REMARKS", "NOTES", "REASON", "ACTION", "URL", "LINK", "PATH",
    "EMAIL", "PHONE", "MOBILE", "CONTACT", "ADDRESS", "STREET", "CITY", "STATE",
    "COUNTRY", "POSTAL", "REGION", "LOCATION", "START", "END", "DATE", "TIME",
    "DATETIME", "TIMESTAMP", "EXPIRY", "EXPIRATION", "VALIDITY", "COUNT", "TOTAL",
    "AMOUNT", "PRICE", "COST", "RATE", "PERCENT", "VALUE", "NUMBER", "NO", "CODE"
]
DOMAIN_WORDS_SORTED = sorted(list(set(DOMAIN_WORDS)), key=len, reverse=True)


# ── MORPHOLOGICAL DECOMPOUNDER ───────────────────────────────────────────────
def split_tokens(raw_name: str) -> List[str]:
    """
    Decompounds any identifier (snake_case, camelCase, PascalCase, or uppercase combined)
    into clean, capitalized English words.
    E.g.: 'STUDENTENROLLMENTDATE' -> ['Student', 'Enrollment', 'Date']
          'DOCTORSPECIALIZATION'  -> ['Doctor', 'Specialization']
          'ORDER_SHIPPING_ADDRESS' -> ['Order', 'Shipping', 'Address']
    """
    name = raw_name.strip()
    if not name:
        return []

    # 1. Delimited by underscores or hyphens
    if "_" in name or "-" in name:
        parts = re.split(r'[_\-]+', name)
        words = []
        for p in parts:
            if p:
                if p.isupper() and len(p) > 3 and not (p in UNIVERSAL_ACRONYMS):
                    words.extend(split_tokens(p))
                else:
                    words.append(p.title())
        return words

    # 2. CamelCase or PascalCase (e.g. StudentEnrollmentDate, orderShippingAddress)
    camel_parts = re.findall(r'[A-Z]?[a-z]+|[A-Z]+(?=[A-Z][a-z]|\d|\W|$)|\d+', name)
    if camel_parts and len(camel_parts) > 1:
        return [p.title() for p in camel_parts]

    # 3. All uppercase un-delimited (e.g. PATIENTADMISSIONDATE, STUDENTROLLNO)
    clean = name.upper()
    if clean in UNIVERSAL_ACRONYMS:
        return [clean]

    tokens = []
    idx = 0
    n = len(clean)

    while idx < n:
        matched = False
        for vocab in DOMAIN_WORDS_SORTED:
            if clean[idx:].startswith(vocab):
                tokens.append(vocab.title())
                idx += len(vocab)
                matched = True
                break
        if not matched:
            remainder = clean[idx:]
            tokens.append(remainder.title())
            break

    return tokens if tokens else [name.title()]


# ── UNIVERSAL TABLE CLASSIFICATION & PURPOSE INFERENCE ───────────────────────
def infer_table_purpose(
    table_name: str,
    columns: Optional[List[dict]] = None,
    existing_comment: Optional[str] = None
) -> str:
    """
    Infers the business purpose and operational responsibility of a database table
    based on its name semantics, column signatures, and structural topology.
    """
    if existing_comment and existing_comment.strip():
        return existing_comment.strip()

    name_upper = table_name.upper().strip()
    words = split_tokens(table_name)
    entity_label = " ".join(words)

    # 1. Audit / History / Log Tables
    if any(k in name_upper for k in ("_LOG", "LOG_", "_AUDIT", "AUDIT_", "_HISTORY", "HIST_", "_ARCHIVE")):
        core = " ".join([w for w in words if w.upper() not in ("LOG", "LOGS", "AUDIT", "HISTORY", "HIST", "ARCHIVE")])
        if core:
            return f"Audit log and chronological history tracking all events and state changes for {core}."
        return f"System activity and audit logging table."

    # 2. Junction / Association / Cross-Reference Tables
    # E.g. STUDENT_COURSES, ORDER_ITEMS, DOCTOR_DEPARTMENTS, ROLE_PERMISSIONS
    is_junction = False
    if any(name_upper.startswith(p) for p in ("MAPPING_", "MAP_", "REL_", "LINK_")) or \
       any(name_upper.endswith(s) for s in ("_MAPPING", "_MAP", "_REL", "_JUNCTION", "_ITEMS")):
        is_junction = True
    elif columns:
        # Non-PK foreign keys pointing to multiple entities
        fk_count = sum(1 for c in columns if (c.get("fk_target") or c.get("name", "").upper().endswith("_ID")) and not c.get("is_pk"))
        # Junction tables typically have >= 2 foreign keys and relatively few columns
        if fk_count >= 2 and len(columns) <= 8:
            is_junction = True

    if is_junction:
        core_parts = [w for w in words if w.upper() not in ("MAPPING", "MAP", "REL", "JUNCTION", "MASTER") and len(w) > 1]
        if len(core_parts) >= 2:
            mid = len(core_parts) // 2
            e1 = " ".join(core_parts[:mid])
            e2 = " ".join(core_parts[mid:])
            return f"Associates and manages many-to-many relationships between {e1} and {e2}."
        return f"Cross-reference mapping table linking related {entity_label} entities."

    # 3. Lookup / Reference / Classification Catalog Tables
    # E.g. COURSE_CATEGORIES, BLOOD_GROUPS, ORDER_STATUSES, PAYMENT_MODES
    is_lookup = False
    if any(name_upper.startswith(p) for p in ("REF_", "LOOKUP_", "CATALOG_", "MASTER_FIX_")) or \
       any(name_upper.endswith(s) for s in ("_TYPE", "_TYPES", "_CATEGORY", "_CATEGORIES", "_STATUS", "_STATUSES", "_CODE", "_CODES")):
        is_lookup = True
    elif columns and len(columns) <= 5:
        col_names = [c.get("name", "").upper() for c in columns]
        if any("CODE" in c or "NAME" in c for c in col_names) and any("DESC" in c for c in col_names):
            is_lookup = True

    if is_lookup:
        core = " ".join([w for w in words if w.upper() not in ("REF", "LOOKUP", "CATALOG", "MASTER", "FIX", "TYPE", "TYPES", "STATUS")])
        return f"Reference lookup catalog defining standardized types, categories, or statuses for {core or entity_label}."

    # 4. Transaction / Operational Event Tables
    # E.g. ORDERS, ATTENDANCE, EXAMINATIONS, ADMISSIONS, APPOINTMENTS, PAYMENTS, VISITS
    TRANSACTION_KEYWORDS = (
        "TRANSACTION", "ORDER", "ATTENDANCE", "APPOINTMENT", "ADMISSION", "DISCHARGE",
        "ENROLLMENT", "PRESCRIPTION", "PAYMENT", "INVOICE", "SHIPMENT", "EXAM",
        "VISIT", "SURGERY", "TIMESHEET", "BILL", "TICKET"
    )
    if any(k in name_upper for k in TRANSACTION_KEYWORDS):
        return f"Transactional event table recording and tracking individual activities for {entity_label}."

    # 5. Core Master Entity Tables
    # E.g. STUDENTS, TEACHERS, PATIENTS, DOCTORS, PRODUCTS, CUSTOMERS, EMPLOYEES, COURSES
    if name_upper.startswith("MASTER_") or name_upper.startswith("TBL_") or name_upper.startswith("T_"):
        core = " ".join([w for w in words if w.upper() not in ("MASTER", "TBL", "T")])
        return f"Core master catalog maintaining authoritative profile and record details for {core}."

    return f"Maintains and manages persistent business records for {entity_label}."


# ── UNIVERSAL COLUMN PURPOSE INFERENCE ───────────────────────────────────────
def infer_column_purpose(
    table_name: str,
    col_name: str,
    data_type: str,
    is_pk: bool,
    fk_target: Optional[str] = None,
    existing_comment: Optional[str] = None
) -> str:
    """
    Infers the role, meaning, and business description of a database column
    across any domain without static schema assumptions.
    """
    if existing_comment and existing_comment.strip():
        return existing_comment.strip()

    col_upper = col_name.strip().upper()

    # 1. Standard Universal Acronyms / System Keys
    if col_upper in UNIVERSAL_ACRONYMS:
        desc = UNIVERSAL_ACRONYMS[col_upper]
        if is_pk and not desc.lower().startswith("primary key"):
            return f"Primary key — {desc}"
        return desc

    # 2. Primary Key
    if is_pk:
        tbl_words = split_tokens(table_name)
        clean_tbl = " ".join([w for w in tbl_words if w.upper() not in ("TBL", "T", "MASTER", "STG")])
        return f"Primary key — uniquely identifies each {clean_tbl.lower()} record."

    # 3. Foreign Key Relationship
    if fk_target:
        ref_parts = fk_target.split(".")
        ref_table = ref_parts[0] if ref_parts else fk_target
        ref_words = split_tokens(ref_table)
        clean_ref = " ".join([w for w in ref_words if w.upper() not in ("TBL", "T", "MASTER")])
        return f"Foreign key referencing {clean_ref} ({fk_target}); establishes relational link."

    words = split_tokens(col_upper)
    clean_label = " ".join(words)

    # 4. Boolean Flags (IS_..., HAS_..., CAN_..., ALLOW_..., ACTIVE_FLAG)
    if col_upper.startswith("IS_") or col_upper.startswith("IS") or col_upper.startswith("HAS_") or \
       col_upper.startswith("CAN_") or col_upper.startswith("ALLOW_") or col_upper.endswith("_FLAG"):
        topic_words = [w for w in words if w.upper() not in ("IS", "HAS", "CAN", "ALLOW", "FLAG")]
        topic = " ".join(topic_words)
        return f"Binary flag indicating whether {topic.lower()} is enabled/applicable (1=true, 0=false)."

    # 5. Temporal Attributes (Dates & Timestamps)
    DATE_SUFFIXES = ("_DATE", "DATE", "_TIME", "TIME", "_TIMESTAMP", "TIMESTAMP", "_AT", "DATETIME")
    if any(col_upper.endswith(s) for s in DATE_SUFFIXES):
        topic_words = [w for w in words if w.upper() not in ("DATE", "TIME", "TIMESTAMP", "AT", "DATETIME")]
        topic = " ".join(topic_words)
        if topic:
            return f"Date/time when {topic.lower()} occurred, is scheduled, or expires."
        return "Date and time of the event."

    # 6. Monetary Amounts & Financials
    FINANCIAL_TERMS = ("_AMOUNT", "AMOUNT", "_AMT", "AMT", "_PRICE", "PRICE", "_FEE", "FEE",
                       "_COST", "COST", "_SALARY", "SALARY", "_BALANCE", "BALANCE",
                       "_DISCOUNT", "DISCOUNT", "_TAX", "TAX", "_PENALTY", "PENALTY", "_TOTAL", "TOTAL")
    if any(col_upper.endswith(t) for t in FINANCIAL_TERMS):
        return f"Monetary amount representing {clean_label.lower()}."

    # 7. Textual Descriptions & Notes
    if any(d in col_upper for d in ("DESCRIPTION", "DESC", "REMARKS", "COMMENT", "COMMENTS", "NOTE", "NOTES", "DETAIL", "DETAILS", "INSTRUCTIONS", "SYMPTOMS")):
        return f"Detailed notes, instructions, or explanatory text regarding {clean_label.lower()}."
    if any(n in col_upper for n in ("NAME", "TITLE")):
        return f"Display name or descriptive title for {clean_label.lower()}."

    # 8. Quantities, Metrics, & Scores
    if any(col_upper == q or col_upper.endswith(f"_{q}") for q in ("COUNT", "QTY", "QUANTITY", "SCORE", "MARKS", "CREDITS", "HOURS", "WEIGHT", "HEIGHT", "UNITS", "PERCENT", "PERCENTAGE")):
        return f"Numeric metric or quantity indicating {clean_label.lower()}."

    # 9. Status & Workflow State
    if any(col_upper.endswith(s) for s in ("_STATUS", "STATUS", "_STATE", "STATE", "_STAGE", "STAGE", "_MODE", "MODE")):
        topic_words = [w for w in words if w.upper() not in ("STATUS", "STATE", "STAGE", "MODE")]
        topic = " ".join(topic_words)
        return f"Current lifecycle status or stage of {topic.lower() or 'the record'} (e.g., pending, active, completed)."

    # 10. Type & Category Classifications
    if any(col_upper.endswith(t) for t in ("_TYPE", "TYPE", "_CATEGORY", "CATEGORY", "_KIND", "KIND", "_CLASS", "CLASS")):
        return f"Classification category or type defining {clean_label.lower()}."

    # 11. Contact Details (Phone, Email, Web)
    if "EMAIL" in col_upper:
        return f"Email address for {clean_label.lower()} communication."
    if any(p in col_upper for p in ("PHONE", "MOBILE", "CONTACT_NO", "CONTACTNO", "TEL")):
        return f"Contact telephone or mobile number for {clean_label.lower()}."
    if any(u in col_upper for u in ("URL", "LINK", "ENDPOINT", "WEBSITE")):
        return f"Web resource or endpoint URL for {clean_label.lower()}."
    if any(a in col_upper for a in ("ADDRESS", "STREET", "CITY", "STATE", "ZIP", "POSTAL", "COUNTRY")):
        return f"Geographical or postal address attribute ({clean_label.lower()})."

    # 12. Code / Identifier References by naming convention
    if col_upper.endswith("_ID") or (col_upper.endswith("ID") and len(col_upper) > 2):
        entity_name = " ".join([w for w in words if w.upper() != "ID"])
        return f"Identifier for {entity_name.lower()}; establishes reference to related record."
    if col_upper.endswith("_CODE") or col_upper.endswith("CODE"):
        return f"Standardized code or abbreviation for {clean_label.lower()}."
    if col_upper.endswith("_NO") or col_upper.endswith("NUMBER") or col_upper.endswith("_NUM"):
        return f"Reference or registration number for {clean_label.lower()}."

    # Fallback to readable grammatical phrase
    return f"{clean_label} attribute recorded for this entity."


# ── AI / LLM DOMAIN SYNTHESIZER (ZERO-DEPENDENCY REST) ───────────────────────
class AIDomainSynthesizer:
    """
    Connects to an LLM (Gemini or OpenAI API) using native Python HTTP REST requests
    without requiring heavy external libraries. Synthesizes deep, contextual business
    descriptions for entire schemas in a single compact API call.
    """
    def __init__(self, api_key: str, provider: str = "auto"):
        self.api_key = api_key.strip()
        if provider == "auto":
            if self.api_key.startswith("AIza"):
                self.provider = "gemini"
            elif self.api_key.startswith("sk-"):
                self.provider = "openai"
            else:
                self.provider = "gemini"
        else:
            self.provider = provider.lower()

    def enhance_schema(
        self,
        raw_schema: Dict[str, dict],
        current_purposes: Dict[str, str],
        current_cols: Dict[str, List[Tuple[str, str, str, bool]]]
    ) -> Tuple[Dict[str, List[Tuple[str, str, str, bool]]], Dict[str, str]]:
        """
        Sends the schema outline to the LLM to learn domain context and refine descriptions.
        """
        # Create a compact schema prompt representation
        prompt_data = {}
        for tbl, meta in raw_schema.items():
            cols = [c["name"] for c in meta.get("columns", [])]
            prompt_data[tbl] = cols

        system_instruction = (
            "You are an expert enterprise database architect. You will receive a database schema JSON (tables and column lists). "
            "Identify the business domain (e.g. School, Hospital, E-commerce, HR, Finance, etc.) and generate accurate, "
            "clear, professional business descriptions for: 1) Each table's purpose, 2) Each column's purpose. "
            "Return ONLY valid JSON matching this schema:\n"
            "{\n"
            '  "tables": {"TABLE_NAME": "Table purpose description"},\n'
            '  "columns": {"TABLE_NAME": {"COLUMN_NAME": "Column purpose description"}}\n'
            "}"
        )

        user_content = f"Here is the database schema structure:\n{json.dumps(prompt_data, indent=2)}"

        try:
            if self.provider == "gemini":
                result_json = self._call_gemini(system_instruction, user_content)
            else:
                result_json = self._call_openai(system_instruction, user_content)

            ai_tables = result_json.get("tables", {})
            ai_columns = result_json.get("columns", {})

            # Merge AI enhancements
            new_purposes = {}
            for tbl, curr_p in current_purposes.items():
                new_purposes[tbl] = ai_tables.get(tbl, curr_p)

            new_cols = {}
            for tbl, cols in current_cols.items():
                updated_list = []
                tbl_ai_cols = ai_columns.get(tbl, {})
                for col_name, dtype, purpose, is_pk in cols:
                    ai_purpose = tbl_ai_cols.get(col_name)
                    final_purpose = ai_purpose if (ai_purpose and len(ai_purpose) > 10) else purpose
                    updated_list.append((col_name, dtype, final_purpose, is_pk))
                new_cols[tbl] = updated_list

            return new_cols, new_purposes

        except Exception as e:
            print(f"[Warning] AI enhancement could not be completed: {e}. Using universal heuristic engine.")
            return current_cols, current_purposes

    def _call_gemini(self, system_instruction: str, content: str) -> dict:
        url = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-2.5-flash:generateContent?key={self.api_key}"
        payload = {
            "contents": [{"parts": [{"text": f"{system_instruction}\n\n{content}"}]}],
            "generationConfig": {"responseMimeType": "application/json"}
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={"Content-Type": "application/json"}
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            text = data["candidates"][0]["content"]["parts"][0]["text"]
            return json.loads(text)

    def _call_openai(self, system_instruction: str, content: str) -> dict:
        url = "https://api.openai.com/v1/chat/completions"
        payload = {
            "model": "gpt-4o-mini",
            "messages": [
                {"role": "system", "content": system_instruction},
                {"role": "user", "content": content}
            ],
            "response_format": {"type": "json_object"}
        }
        req = urllib.request.Request(
            url,
            data=json.dumps(payload).encode("utf-8"),
            headers={
                "Content-Type": "application/json",
                "Authorization": f"Bearer {self.api_key}"
            }
        )
        with urllib.request.urlopen(req, timeout=30) as resp:
            data = json.loads(resp.read().decode("utf-8"))
            text = data["choices"][0]["message"]["content"]
            return json.loads(text)


# ── MAIN LEARNER CONTROLLER ──────────────────────────────────────────────────
class SchemaLearner:
    """
    Coordinates multi-domain heuristic learning, structural relationship analysis,
    and optional AI enhancement.
    """
    def __init__(self, use_ai: bool = False, ai_api_key: Optional[str] = None):
        self.use_ai = use_ai
        self.ai_api_key = ai_api_key or os.environ.get("GEMINI_API_KEY") or os.environ.get("OPENAI_API_KEY")

    def enrich_schema(self, raw_schema: Dict[str, dict]) -> Tuple[Dict[str, List[Tuple[str, str, str, bool]]], Dict[str, str]]:
        processed_schema = {}
        table_purposes = {}

        for tbl_name, tbl_meta in raw_schema.items():
            tbl_cols = tbl_meta.get("columns", [])
            tbl_purpose = infer_table_purpose(
                table_name=tbl_name,
                columns=tbl_cols,
                existing_comment=tbl_meta.get("purpose")
            )
            table_purposes[tbl_name] = tbl_purpose

            col_list = []
            for col in tbl_cols:
                col_name = col["name"]
                dtype = col.get("type", "VARCHAR")
                is_pk = bool(col.get("is_pk", False))
                fk_target = col.get("fk_target")
                comment = col.get("comment")

                purpose = infer_column_purpose(
                    table_name=tbl_name,
                    col_name=col_name,
                    data_type=dtype,
                    is_pk=is_pk,
                    fk_target=fk_target,
                    existing_comment=comment
                )
                col_list.append((col_name, dtype, purpose, is_pk))

            processed_schema[tbl_name] = col_list

        # Optional: AI domain enhancement
        if self.use_ai and self.ai_api_key:
            print("      -> Querying AI Domain Synthesizer for deep contextual descriptions...")
            ai_synthesizer = AIDomainSynthesizer(api_key=self.ai_api_key)
            processed_schema, table_purposes = ai_synthesizer.enhance_schema(
                raw_schema=raw_schema,
                current_purposes=table_purposes,
                current_cols=processed_schema
            )

        return processed_schema, table_purposes
