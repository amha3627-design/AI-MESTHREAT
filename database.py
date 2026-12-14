import sqlite3
from pathlib import Path
from datetime import datetime
#==========================================
#Database Configuration
#==========================================
BASE_DIR = Path(__file__).resolve().parent.parent
DB_PATH = BASE_DIR / "database" / "saudi_domains.db"
#Create database directory if it does not exist
DB_PATH.parent.mkdir(parents=True, exist_ok=True)
#==========================================
#Database Connection
#==========================================
def connect_db():
  connection = sqlite3.connect(DB_PATH)

  connection.row_factory = sqlite3.Row
  return connection
#==========================================
#Helper Functions
#==========================================
def get_current_datetime():
 return datetime.now().isoformat(timespec="seconds")
 def add_column_if_missing(dbcursor, table_name, column_name, column_definition):
  dbcursor.execute(f"PRAGMA table_info({table_name})")

 columns = [column["name"] for column in dbcursor.fetchall()]

 if column_name not in columns:

    dbcursor.execute(
        f"ALTER TABLE {table_name} ADD COLUMN {column_name} {column_definition}"
    )

#==========================================
#Create Database Tables
#==========================================

 def create_table():
  connection = connect_db()

 dbcursor = connection.cursor()

# --------------------------------------
# 1. Official Domains
# --------------------------------------

 dbcursor.execute("""
    CREATE TABLE IF NOT EXISTS official_domains (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        institution_name TEXT NOT NULL,

        domain TEXT NOT NULL UNIQUE,

        category TEXT NOT NULL,

        official_source TEXT,

        verification_date TEXT

    )
""")

# --------------------------------------
# 2. Official Senders
# --------------------------------------

 dbcursor.execute("""
    CREATE TABLE IF NOT EXISTS official_senders (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        sender_id TEXT NOT NULL UNIQUE,

        sender_type TEXT NOT NULL,

        institution_name TEXT NOT NULL,

        official_source TEXT,

        verification_date TEXT

    )
""")

# --------------------------------------
# 3. Institution Aliases
# --------------------------------------

 dbcursor.execute("""
    CREATE TABLE IF NOT EXISTS institution_aliases (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        domain TEXT NOT NULL,

        alias TEXT NOT NULL,

        FOREIGN KEY (domain)
        REFERENCES official_domains(domain),

        UNIQUE(domain, alias)

    )
""")

# --------------------------------------
# 4. Sender Aliases
# --------------------------------------

 dbcursor.execute("""
    CREATE TABLE IF NOT EXISTS sender_aliases (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        sender_id TEXT NOT NULL,

        alias TEXT NOT NULL,

        UNIQUE(sender_id, alias)

    )
""")

# --------------------------------------
# 5. Issue Reports
# --------------------------------------

 dbcursor.execute("""
    CREATE TABLE IF NOT EXISTS issue_reports (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        issue_type TEXT NOT NULL,

        description TEXT NOT NULL,

        analysis_channel TEXT,

        error_details TEXT,

        downtime_minutes INTEGER,

        status TEXT DEFAULT 'Pending',

        created_at TEXT NOT NULL

    )
""")

# --------------------------------------
# 6. Domain Requests
# --------------------------------------

 dbcursor.execute("""
    CREATE TABLE IF NOT EXISTS domain_requests (

        id INTEGER PRIMARY KEY AUTOINCREMENT,

        domain TEXT NOT NULL UNIQUE,

        institution_name TEXT,

        reason TEXT,

        occurrence_count INTEGER DEFAULT 1,

        evidence TEXT,

        status TEXT DEFAULT 'Pending',

        created_at TEXT NOT NULL,

        updated_at TEXT NOT NULL

    )
""")

# --------------------------------------
# 7. System Downtime
# --------------------------------------

 dbcursor.execute("""
    CREATE TABLE IF NOT EXISTS system_downtime (

        id INTEGER PRIMARY KEY AUTOINCREMENT,start_time TEXT NOT NULL,

        end_time TEXT,

        duration_minutes INTEGER,

        reason TEXT

    )
""")

# --------------------------------------
# Database Migration
# --------------------------------------

 add_column_if_missing(
    dbcursor,
    "official_domains",
    "verification_date",
    "TEXT"
)

 add_column_if_missing(
    dbcursor,
    "official_senders",
    "sender_type",
    "TEXT"
)

 add_column_if_missing(
    dbcursor,
    "official_senders",
    "official_source",
    "TEXT"
)

 add_column_if_missing(
    dbcursor,
    "official_senders",
    "verification_date",
    "TEXT"
)

 add_column_if_missing(
    dbcursor,
    "issue_reports",
    "analysis_channel",
    "TEXT"
)

 add_column_if_missing(
    dbcursor,
    "issue_reports",
    "error_details",
    "TEXT"
)

 add_column_if_missing(
    dbcursor,
    "issue_reports",
    "downtime_minutes",
    "INTEGER"
)

 add_column_if_missing(
    dbcursor,
    "issue_reports",
    "status",
    "TEXT DEFAULT 'Pending'"
)

 add_column_if_missing(
    dbcursor,
    "domain_requests",
    "occurrence_count",
    "INTEGER DEFAULT 1"
)

 add_column_if_missing(
    dbcursor,
    "domain_requests",
    "evidence",
    "TEXT"
)

 add_column_if_missing(
    dbcursor,
    "domain_requests",
    "status",
    "TEXT DEFAULT 'Pending'"
)

 add_column_if_missing(
    dbcursor,
    "domain_requests",
    "updated_at",
    "TEXT"
)

 connection.commit()

 connection.close()
#==========================================
#Domain Management
#==========================================
def normalize_domain(domain):
 domain = domain.strip().lower()

 domain = domain.replace("https://", "")
 domain = domain.replace("http://", "")

 domain = domain.split("/")[0]
 domain = domain.split(":")[0]

 if domain.startswith("www."):

    domain = domain[4:]

 return domain

def add_domain(
institution_name,
domain,
category,
official_source=None,
verification_date=None
):
 connection = connect_db()

 dbcursor = connection.cursor()

 domain = normalize_domain(domain)

 dbcursor.execute("""
    INSERT INTO official_domains (
        institution_name,
        domain,
        category,
        official_source,
        verification_date
    )
    VALUES (?, ?, ?, ?, ?)

    ON CONFLICT(domain)
    DO UPDATE SET

        institution_name = excluded.institution_name,
        category = excluded.category,
        official_source = excluded.official_source,
        verification_date = excluded.verification_date
""", (
    institution_name,
    domain,
    category,
    official_source,
    verification_date
))

 connection.commit()

 connection.close()
def get_domain(domain):
 connection = connect_db()

 dbcursor = connection.cursor()

 domain = normalize_domain(domain)

 dbcursor.execute("""
    SELECT *
    FROM official_domains
    WHERE domain = ?
""", (domain,))

 result = dbcursor.fetchone()

 connection.close()

 return dict(result) if result else None
def get_all_domains():
 connection = connect_db()

 dbcursor = connection.cursor()

 dbcursor.execute("""
    SELECT *
    FROM official_domains
    ORDER BY institution_name
""")

 results = [dict(row) for row in dbcursor.fetchall()]

 connection.close()

 return results
#==========================================
#Institution Aliases
#==========================================
def add_domain_alias(domain, alias):
 connection = connect_db()

 dbcursor = connection.cursor()

 domain = normalize_domain(domain)

 dbcursor.execute("""
    INSERT OR IGNORE INTO institution_aliases (
        domain,
        alias
    )
    VALUES (?, ?)
""", (domain, alias))

 connection.commit()

 connection.close()
def get_domain_aliases(domain):
 connection = connect_db()

 dbcursor = connection.cursor()

 domain = normalize_domain(domain)

 dbcursor.execute("""
    SELECT alias
    FROM institution_aliases
    WHERE domain = ?
""", (domain,))

 results = [row["alias"] for row in dbcursor.fetchall()]

 connection.close()

 return results

#==========================================
#Official Sender Management
#==========================================
def add_official_sender(
sender_id,
sender_type,institution_name,
official_source=None,
verification_date=None
):
 connection = connect_db()

 dbcursor = connection.cursor()

 dbcursor.execute("""
    INSERT OR IGNORE INTO official_senders (
        sender_id,
        sender_type,
        institution_name,
        official_source,
        verification_date
    )
    VALUES (?, ?, ?, ?, ?)
""", (
    sender_id,
    sender_type,
    institution_name,
    official_source,
    verification_date
))

 dbcursor.execute("""
    UPDATE official_senders
    SET
        sender_type = ?,
        institution_name = ?,
        official_source = ?,
        verification_date = ?
    WHERE sender_id = ?
""", (
    sender_type,
    institution_name,
    official_source,
    verification_date,
    sender_id
))

 connection.commit()

 connection.close()
def get_official_sender(sender_id):
 connection = connect_db()

 dbcursor = connection.cursor()

 dbcursor.execute("""
    SELECT *
    FROM official_senders
    WHERE sender_id = ?
""", (sender_id,))

 result = dbcursor.fetchone()

 connection.close()

 return dict(result) if result else None

#==========================================
#Sender Aliases
#==========================================
def add_sender_alias(sender_id, alias):
 connection = connect_db()

 dbcursor = connection.cursor()

 dbcursor.execute("""
    INSERT OR IGNORE INTO sender_aliases (
        sender_id,
        alias
    )
    VALUES (?, ?)
""", (sender_id, alias))

 connection.commit()

 connection.close()
def get_sender_aliases(sender_id):
 connection = connect_db()

 dbcursor = connection.cursor()

 dbcursor.execute("""
    SELECT alias
    FROM sender_aliases
    WHERE sender_id = ?
""", (sender_id,))

 results = [row["alias"] for row in dbcursor.fetchall()]

 connection.close()

 return results
#==========================================
#Issue Reports Management
#==========================================
def add_issue_report(
issue_type,
description,
error_details=None,
downtime_minutes=None,
analysis_channel=None
):
 connection = connect_db()

 dbcursor = connection.cursor()

 dbcursor.execute("""
    INSERT INTO issue_reports (

        issue_type,
        description,
        analysis_channel,
        error_details,
        downtime_minutes,
        status,
        created_at

    )
    VALUES (?, ?, ?, ?, ?, ?, ?)
""", (
    issue_type,
    description,
    analysis_channel,
    error_details,
    downtime_minutes,
    "Pending",
    get_current_datetime()
))

 report_id = dbcursor.lastrowid

 connection.commit()

 connection.close()

 return report_id
def get_issue_reports():
 connection = connect_db()

 dbcursor = connection.cursor()

 dbcursor.execute("""
    SELECT *
    FROM issue_reports
    ORDER BY created_at DESC
""")

 results = [dict(row) for row in dbcursor.fetchall()]

 connection.close()

 return results
def update_issue_status(report_id, new_status):
 connection = connect_db()

 dbcursor = connection.cursor()

 dbcursor.execute("""
    UPDATE issue_reports
    SET status = ?
    WHERE id = ?
""", (new_status, report_id))

 connection.commit()

 connection.close()
#==========================================
#Domain Requests Management
#==========================================
def add_domain_request(
domain,
institution_name=None,
reason=None,
occurrence_count=1,
evidence=None
):

 connection = connect_db()
 dbcursor = connection.cursor()

 domain = normalize_domain(domain)

# Prevent requesting an already registered domain
 dbcursor.execute("""
    SELECT id
    FROM official_domains
    WHERE domain = ?
""", (domain,))

 if dbcursor.fetchone():
    connection.close()
    return False

 current_time = get_current_datetime()

# Check for an existing request
 dbcursor.execute("""
    SELECT *
    FROM domain_requests
    WHERE domain = ?
""", (domain,))

 existing_request = dbcursor.fetchone()

 if existing_request:

    if existing_request["status"] != "Pending":
        connection.close()
        return False

    old_reason = existing_request["reason"] or ""
    old_evidence = existing_request["evidence"] or ""

    new_reason = reason or ""
    new_evidence = evidence or ""

    combined_reason = old_reason

    if new_reason and new_reason not in old_reason:
        combined_reason = (
            old_reason + "\n---\n" + new_reason
            if old_reason else new_reason
        )

    combined_evidence = old_evidence

    if new_evidence and new_evidence not in old_evidence:
        combined_evidence = (
            old_evidence + "\n" + new_evidence
            if old_evidence else new_evidence
        )

    dbcursor.execute("""
        UPDATE domain_requests
        SET
            occurrence_count = occurrence_count + ?,
            institution_name = COALESCE(institution_name, ?),
            reason = ?,
            evidence = ?,
            updated_at = ?
        WHERE domain = ?
    """, (
        max(1, occurrence_count),
        institution_name,
        combined_reason,
        combined_evidence,
        current_time,
        domain
    ))

    connection.commit()
    connection.close()
    return True

# Create a new request
 dbcursor.execute("""
    INSERT INTO domain_requests (
        domain,
        institution_name,
        reason,
        occurrence_count,
        evidence,
        status,
        created_at,
        updated_at
    )
    VALUES (?, ?, ?, ?, ?, ?, ?, ?)
""", (
    domain,
    institution_name,
    reason,
    max(1, occurrence_count),
    evidence,
    "Pending",
    current_time,
    current_time
))

 connection.commit()
 connection.close()

 return True

def get_domain_requests():
 connection = connect_db()

 dbcursor = connection.cursor()

 dbcursor.execute("""
    SELECT *
    FROM domain_requests
    ORDER BY updated_at DESC
""")

 results = [dict(row) for row in dbcursor.fetchall()]

 connection.close()

 return results
def update_domain_request_status(request_id, new_status):
 connection = connect_db()

 dbcursor = connection.cursor()

 dbcursor.execute("""
    UPDATE domain_requests
    SET
        status = ?,
        updated_at = ?
    WHERE id = ?
""", (
    new_status,
    get_current_datetime(),
    request_id
))

 connection.commit()

 connection.close()
def approve_domain_request(
request_id,
category,
official_source,
verification_date
):

 connection = connect_db()
 dbcursor = connection.cursor()

# Validate approval information
 if not category or not category.strip():
    connection.close()
    return False

 if not official_source or not official_source.strip():
    connection.close()
    return False

 if not verification_date or not verification_date.strip():
    connection.close()
    return False

 dbcursor.execute("""
    SELECT *
    FROM domain_requests
    WHERE id = ?
    AND status = 'Pending'
""", (request_id,))

 request = dbcursor.fetchone()

 if not request or not request["institution_name"]:
    connection.close()
    return False

 domain = normalize_domain(request["domain"])

 dbcursor.execute("""
    INSERT INTO official_domains (
        institution_name,
        domain,
        category,
        official_source,
        verification_date
    )
    VALUES (?, ?, ?, ?, ?)

    ON CONFLICT(domain)
    DO UPDATE SET
        institution_name = excluded.institution_name,
        category = excluded.category,
        official_source = excluded.official_source,
        verification_date = excluded.verification_date
""", (
    request["institution_name"],
    domain,
    category.strip(),
    official_source.strip(),
    verification_date.strip()
))

 dbcursor.execute("""
    UPDATE domain_requests
    SET
        status = 'Approved',
        updated_at = ?
    WHERE id = ?
""", (
    get_current_datetime(),
    request_id
))

 connection.commit()
 connection.close()

 return True
#==========================================
#System Downtime Management
#==========================================
def start_downtime(reason=None):
 connection = connect_db()

 dbcursor = connection.cursor()

 dbcursor.execute("""
    INSERT INTO system_downtime (
        start_time,
        reason
    )
    VALUES (?, ?)
""", (
    get_current_datetime(),
    reason
))

 downtime_id = dbcursor.lastrowid

 connection.commit()

 connection.close()

 return downtime_id
def end_downtime(downtime_id):
 connection = connect_db()

 dbcursor = connection.cursor()

 dbcursor.execute("""
    SELECT start_time
    FROM system_downtime
    WHERE id = ?
    AND end_time IS NULL
""", (downtime_id,))

 record = dbcursor.fetchone()

 if not record:

    connection.close()

    return False

 end_time = datetime.now()

 start_time = datetime.fromisoformat(record["start_time"])

 duration = int((end_time - start_time).total_seconds() / 60)

 dbcursor.execute("""
    UPDATE system_downtime
    SET
        end_time = ?,
        duration_minutes = ?
    WHERE id = ?
""", (
    end_time.isoformat(timespec="seconds"),
    duration,
    downtime_id
))

 connection.commit()

 connection.close()

 return duration
def get_active_downtime():
 connection = connect_db()

 dbcursor = connection.cursor()

 dbcursor.execute("""
    SELECT *
    FROM system_downtime
    WHERE end_time IS NULL
    ORDER BY start_time DESC
    LIMIT 1
""")

 result = dbcursor.fetchone()

 connection.close()

 return dict(result) if result else None
def get_downtime_records():
 connection = connect_db()

 dbcursor = connection.cursor()

 dbcursor.execute("""
    SELECT *
    FROM system_downtime
    ORDER BY start_time DESC
""")

 results = [dict(row) for row in dbcursor.fetchall()]

 connection.close()

 return results
#==========================================
#Initialize Database
#==========================================
 create_table()