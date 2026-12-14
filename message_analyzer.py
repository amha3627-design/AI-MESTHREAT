import re

from modules.url_extractor import extract_urls
from modules.domain_checker import check_domain

SUSPICIOUS_KEYWORDS = [
"verify your account",
"verify your identity",
"account suspended",
"account blocked",
"urgent action",
"click here",
"confirm your password",
"update your payment",
"limited time",
"تحقق من حسابك",
"تأكيد حسابك",
"تم إيقاف حسابك",
"تم تعليق حسابك",
"حسابك موقوف",
"اضغط هنا",
"حدث بياناتك",
"تحديث بياناتك",
"كلمة المرور",
"بياناتك البنكية",
"بشكل عاجل",
"فورا",
"فوراً"
]

def analyze_message(message):
    if not isinstance(message, str) or not message.strip():
        raise ValueError("Message cannot be empty")

    normalized_message = message.casefold()

    reasons = []
    matched_keywords = []

    for keyword in SUSPICIOUS_KEYWORDS:
        if keyword.casefold() in normalized_message:
            matched_keywords.append(keyword)

    if matched_keywords:
        reasons.append({
            "description": "Suspicious language detected",
            "details": ", ".join(matched_keywords)
        })

    urls = extract_urls(message)

    link_results = []

    for url in urls:
        domain_result = check_domain(url)

        link_results.append({
            "url": url,
            "result": domain_result
        })

        if domain_result["status"] == "unverified":
            reasons.append({
                "description": "A link uses a domain not found in the local database",
                "details": domain_result.get("domain")
            })

        elif domain_result["status"] == "invalid":
            reasons.append({
                "description": "A link could not be parsed correctly",
                "details": url
            })

    # Detect urgency and credential requests
    urgency_patterns = [
        r"\bwithin\s+\d+\s+(minute|minutes|hour|hours)\b",
        r"\bimmediately\b",
        r"\burgent\b",
        r"خلال\s+\d+\s*(دقيقة|دقائق|ساعة|ساعات)",
        r"فوراً|فورا|عاجل"
    ]

    urgency_detected = any(
        re.search(pattern, normalized_message)
        for pattern in urgency_patterns
    )

    if urgency_detected:
        reasons.append({
            "description": "Urgency language detected",
            "details": "The message may pressure the recipient to act quickly."
        })

    credential_terms = [
        "password",
        "passcode",
        "bank details",
        "card number",
        "كلمة المرور",
        "الرقم السري",
        "رقم البطاقة",
        "بيانات البطاقة"
    ]

    credential_detected = any(
        term.casefold() in normalized_message
        for term in credential_terms
    )

    if credential_detected:
        reasons.append({
            "description": "Sensitive information is mentioned",
            "details": "The message refers to passwords or financial information."
        })

    return {
    "reasons": reasons,
    "links": link_results,
    "matched_keywords": matched_keywords,
    "urgency_detected": urgency_detected,
    "credential_detected": credential_detected,
    "url_count": len(urls)
}