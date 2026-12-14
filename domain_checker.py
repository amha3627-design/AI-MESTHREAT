from urllib.parse import urlparse

from modules.database import (
get_domain,
get_domain_aliases
)

from modules.text_normalizer import (
normalize_text,
compare_institution_names
)

def extract_domain(url):
 if not url:
     return None
 value = url.strip()

 if value.startswith("www."):
    value = "https://" + value

 if "://" not in value:
    value = "https://" + value

 try:
    parsed = urlparse(value)
    hostname = parsed.hostname

    if not hostname:
        return None

    hostname = hostname.lower().rstrip(".")

    # Remove www prefix
    if hostname.startswith("www."):
        hostname = hostname[4:]
        return hostname
 except Exception:
  return None

def check_domain(url, claimed_institution=None):
 hostname = extract_domain(url)

 if not hostname:
    return {
        "status": "invalid",
        "domain": None,
        "institution": None,
        "institution_en": None,
        "institution_ar": None,
        "aliases": [],
        "name_match": "not_checked",
        "message": "Invalid or unreadable URL"
    }

# Check the exact host first
 record = get_domain(hostname)

 if not record:
    return {
        "status": "unverified",
        "domain": hostname,
        "institution": None,
        "institution_en": None,
        "institution_ar": None,
        "aliases": [],
        "name_match": "not_checked",
        "message": "Domain was not found in the local database"
    }

 aliases = get_domain_aliases(hostname)

 institution_en = record.get("institution_name_en")
 institution_ar = record.get("institution_name_ar")

 if not institution_en:
    institution_en = record.get("institution_name")

 if not institution_ar:
    institution_ar = None

 official_names = [
    name for name in [
        institution_en,
        institution_ar,
        record.get("institution_name")
    ] if name
]

 official_names.extend(
    item["alias"] for item in aliases
)

 name_match = "not_checked"

 if claimed_institution:
    comparisons = [
        compare_institution_names(
            claimed_institution,
            official_name
        )
        for official_name in official_names
    ]

    if "exact_match" in comparisons:
        name_match = "exact_match"
    elif "similar_match" in comparisons:
        name_match = "similar_match"
    else:
        name_match = "no_match"

 return {
    "status": "listed",
    "domain": hostname,
    "institution": record.get("institution_name"),
    "institution_en": institution_en,
    "institution_ar": institution_ar,
    "aliases": [
        item["alias"] for item in aliases
    ],
    "name_match": name_match,
    "message": "Domain exists in the local official-domain list"
}