import sqlite3
from pathlib import Path
#==========================================
#Database Path
#==========================================
BASE_DIR = Path(__file__).resolve().parent
DB_PATH = BASE_DIR / "database" / "saudi_domains.db"
DB_PATH.parent.mkdir(parents=True, exist_ok=True)
#==========================================
#Verification Date
#==========================================
VERIFICATION_DATE = "2026-12-14"
#==========================================
#Saudi Official Domains
#==========================================
domains = [
# Government
{
    "institution_name": "وزارة المالية | Ministry of Finance",
    "domain": "mof.gov.sa",
    "category": "Government",
    "official_source": "https://www.mof.gov.sa/ar/"
},
{
    "institution_name": "وزارة العدل | Ministry of Justice",
    "domain": "moj.gov.sa",
    "category": "Government",
    "official_source": "https://www.moj.gov.sa/ar/pages/default.aspx"
},
{
    "institution_name": "وزارة الصحة | Ministry of Health",
    "domain": "moh.gov.sa",
    "category": "Government",
    "official_source": "https://www.moh.gov.sa/pages/default.aspx"
},
{
    "institution_name": "وزارة الداخلية | Ministry of Interior",
    "domain": "moi.gov.sa",
    "category": "Government",
    "official_source": "https://moi.gov.sa/"
},
{
    "institution_name": "وزارة الخارجية | Ministry of Foreign Affairs",
    "domain": "mofa.gov.sa",
    "category": "Government",
    "official_source": "https://www.mofa.gov.sa/ar/Pages/default.aspx"
},
{
    "institution_name": "وزارة الدفاع | Ministry of Defense",
    "domain": "mod.gov.sa",
    "category": "Government",
    "official_source": "https://mod.gov.sa/ar/Pages/default.aspx"
},
{
    "institution_name": "وزارة البيئة والمياه والزراعة | MEWA",
    "domain": "mewa.gov.sa",
    "category": "Government",
    "official_source": "https://www.mewa.gov.sa"
},
{
    "institution_name": "وزارة السياحة | Ministry of Tourism",
    "domain": "mt.gov.sa",
    "category": "Government",
    "official_source": "https://mt.gov.sa/ar"
},
{
    "institution_name": "وزارة التعليم | Ministry of Education",
    "domain": "moe.gov.sa",
    "category": "Government",
    "official_source": "https://www.moe.gov.sa/ar"
},
{
    "institution_name": "وزارة التجارة | Ministry of Commerce",
    "domain": "mc.gov.sa",
    "category": "Government",
    "official_source": "https://mc.gov.sa/ar/pages/default.aspx"
},

# Banking & Financial
{
    "institution_name": "البنك الأهلي السعودي | Saudi National Bank",
    "domain": "alahli.com",
    "category": "Banking & Financial",
    "official_source": "https://www.alahli.com/ar/pages/personal-banking"
},
{
    "institution_name": "مصرف الراجحي | Al Rajhi Bank",
    "domain": "alrajhibank.com.sa",
    "category": "Banking & Financial",
    "official_source": "https://www.alrajhibank.com.sa"
},
{
    "institution_name": "مصرف الإنماء | Alinma Bank",
    "domain": "alinma.com",
    "category": "Banking & Financial",
    "official_source": "https://www.alinma.com/ar"
},
{
    "institution_name": "بنك الرياض | Riyad Bank",
    "domain": "riyadbank.com",
    "category": "Banking & Financial",
    "official_source": "https://www.riyadbank.com/ar/"
},
{
    "institution_name": "البنك السعودي الأول | Saudi Awwal Bank",
    "domain": "sab.com",
    "category": "Banking & Financial",
    "official_source": "https://www.sab.com/ar/personal/"
},
{
    "institution_name": "البنك العربي الوطني | Arab National Bank",
    "domain": "anb.com.sa",
    "category": "Banking & Financial",
    "official_source": "https://anb.com.sa/ar/web/anb"
},

# University
{
    "institution_name": "جامعة الباحة | Al-Baha University",
    "domain": "bu.edu.sa",
    "category": "University",
    "official_source": "https://bu.edu.sa/ar"
},
{
    "institution_name": "جامعة أم القرى | Umm Al-Qura University",
    "domain": "uqu.edu.sa",
    "category": "University",
    "official_source": "https://uqu.edu.sa"
},
{
    "institution_name": "جامعة الأميرة نورة | Princess Nourah University",
    "domain": "pnu.edu.sa",
    "category": "University",
    "official_source": "https://pnu.edu.sa/ar/Pages/Home.aspx"
},
{
    "institution_name": "جامعة الإمام محمد بن سعود | Imam Mohammad Ibn Saud University",
    "domain": "imamu.edu.sa",
    "category": "University",
    "official_source": "https://imamu.edu.sa/ar"
},
{
    "institution_name": "جامعة الملك سعود | King Saud University",
    "domain": "ksu.edu.sa",
    "category": "University",
    "official_source": "https://ksu.edu.sa"
},
{
    "institution_name": "جامعة الملك عبدالعزيز | King Abdulaziz University",
    "domain": "kau.edu.sa",
    "category": "University",
    "official_source": "https://kau.edu.sa/ar"
},
{
    "institution_name": "جامعة الملك فهد للبترول والمعادن | KFUPM",
    "domain": "kfupm.edu.sa",
    "category": "University",
    "official_source": "https://admissions.kfupm.edu.sa"
},
{
    "institution_name": "جامعة الملك فيصل | King Faisal University",
    "domain": "kfu.edu.sa",
    "category": "University",
    "official_source": "https://www.kfu.edu.sa/ar/Pages/Home.aspx"
},

# Telecommunications & Technology
{
    "institution_name": "شركة الاتصالات السعودية | STC",
    "domain": "stc.com.sa",
    "category": "Telecommunications & Technology",
    "official_source": "https://www.stc.com.sa/ar/personal/home.html"
},
{
    "institution_name": "شركة موبايلي | Mobily",
    "domain": "mobily.com.sa",
    "category": "Telecommunications & Technology",
    "official_source": "https://www.mobily.com.sa/web/ar/home/personal"
},
{
    "institution_name": "شركة زين السعودية | Zain KSA",
    "domain": "sa.zain.com",
    "category": "Telecommunications & Technology",
    "official_source": "https://sa.zain.com/ar"
},

# National Platforms
{
    "institution_name": "منصة أبشر | Absher",
    "domain": "absher.sa",
    "category": "National Platform",
    "official_source": "https://www.absher.sa/portal/landing.html"
},
{
    "institution_name": "منصة ناجز | Najiz",
    "domain": "najiz.sa",
    "category": "National Platform",
    "official_source": "https://najiz.sa/applications/landing"
},
{
    "institution_name": "منصة توكلنا | Tawakkalna",
    "domain": "ta.sdaia.gov.sa",
    "category": "National Platform",
    "official_source": "https://ta.sdaia.gov.sa/home"
},
{
    "institution_name": "النفاذ الوطني الموحد | Nafath",
    "domain": "iam.gov.sa",
    "category": "National Platform",
    "official_source": "https://www.iam.gov.sa/authservice/userauthservice"
},
{
    "institution_name": "منصة اعتماد | Etimad",
    "domain": "etimad.sa",
    "category": "National Platform",
    "official_source": "https://portal.etimad.sa"
}
]
#==========================================
#Insert Domains into Database
#==========================================

def insert_domains():
 connection = sqlite3.connect(DB_PATH)

 dbcursor = connection.cursor()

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

 inserted = 0
 updated = 0

 for item in domains:

    dbcursor.execute("""
        SELECT id
        FROM official_domains
        WHERE domain = ?
    """, (item["domain"],))

    existing_domain = dbcursor.fetchone()

    if existing_domain:

        dbcursor.execute("""
            UPDATE official_domains

            SET institution_name = ?,
                category = ?,
                official_source = ?,
                verification_date = ?

            WHERE domain = ?
        """, (
            item["institution_name"],
            item["category"],
            item["official_source"],
            VERIFICATION_DATE,
            item["domain"]
        ))

        updated += 1

    else:

        dbcursor.execute("""
            INSERT INTO official_domains (

                institution_name,
                domain,
                category,
                official_source,
                verification_date

            )

            VALUES (?, ?, ?, ?, ?)
            """, (
            item["institution_name"],
            item["domain"],
            item["category"],
            item["official_source"],
            VERIFICATION_DATE
        ))

        inserted += 1

 connection.commit()

# Verify inserted records and dates
 dbcursor.execute("""
    SELECT COUNT(*)
    FROM official_domains
    WHERE domain IN (
        SELECT domain
        FROM official_domains
        WHERE verification_date = ?
    )
""", (VERIFICATION_DATE,))

 verified_count = dbcursor.fetchone()[0]

# Count all records in the database
 dbcursor.execute("""
    SELECT COUNT(*)
    FROM official_domains
""")

 total_domains = dbcursor.fetchone()[0]

# Count records from this seed list with the expected date
 dbcursor.execute("""
    SELECT COUNT(*)
    FROM official_domains
    WHERE domain IN (
        "mof.gov.sa",
        "moj.gov.sa",
        "moh.gov.sa",
        "moi.gov.sa",
        "mofa.gov.sa",
        "mod.gov.sa",
        "mewa.gov.sa",
        "mt.gov.sa",
        "moe.gov.sa",
        "mc.gov.sa",
        "alahli.com",
        "alrajhibank.com.sa",
        "alinma.com",
        "riyadbank.com",
        "sab.com",
        "anb.com.sa",
        "bu.edu.sa",
        "uqu.edu.sa",
        "pnu.edu.sa",
        "imamu.edu.sa",
        "ksu.edu.sa",
        "kau.edu.sa",
        "kfupm.edu.sa",
        "kfu.edu.sa",
        "stc.com.sa",
        "mobily.com.sa",
        "sa.zain.com",
        "absher.sa",
        "najiz.sa",
        "ta.sdaia.gov.sa",
        "iam.gov.sa",
        "etimad.sa"
    )
    AND verification_date = ?
""", (VERIFICATION_DATE,))

 confirmed_count = dbcursor.fetchone()[0]

 connection.commit()
 connection.close()

 print("\n===================================")
 print("SAUDI DOMAINS DATABASE")
 print("===================================")

 print(f"New domains inserted: {inserted}")
 print(f"Existing domains updated: {updated}")
 print(f"Total domains in database: {total_domains}")
 print(f"Domains with verified date: {confirmed_count}")

 if confirmed_count == len(domains):
    print("SUCCESS: All 32 domains have the correct verification date.")
 else:
    print("WARNING: Some domains are missing or have an incorrect date.")

 print("===================================")
#==========================================
#Run Program
#==========================================
if __name__ == "__main__":
 insert_domains()