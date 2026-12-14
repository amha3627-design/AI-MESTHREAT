from modules.database import (
get_official_sender,
get_sender_aliases
)

from modules.domain_checker import check_domain
from modules.text_normalizer import compare_institution_names

def analyze_sender(
 sender_type,
 sender_value,
 claimed_institution=None
):
 sender_type = sender_type.strip().lower()
 sender_value = sender_value.strip()

 result = {
    "sender": sender_value,
    "sender_type": sender_type,
    "sender_status": "unverified",
    "institution": None,
    "institution_en": None,
    "institution_ar": None,
    "domain": None,
    "name_match": "not_checked",
    "reasons": []
}

# Email sender
 if sender_type in ["email", "e-mail"]:
    if "@" not in sender_value:
        result["sender_status"] = "invalid"
        result["reasons"].append(
            "The sender email address is invalid."
        )
        return result

    email_domain = sender_value.rsplit("@", 1)[1].lower()
    domain_result = check_domain(
        "https://" + email_domain,
        claimed_institution
    )

    result["domain"] = domain_result.get("domain")
    result["institution"] = domain_result.get("institution")
    result["institution_en"] = domain_result.get("institution_en")
    result["institution_ar"] = domain_result.get("institution_ar")
    result["name_match"] = domain_result.get("name_match")

    if domain_result["status"] == "listed":
        result["sender_status"] = "listed_domain"
        result["reasons"].append(
            "The email domain is listed in the local database."
        )
    else:
        result["sender_status"] = "unverified_domain"
        result["reasons"].append(
            "The email domain was not found in the local database."
        )

    if result["name_match"] == "no_match":
        result["reasons"].append(
            "The claimed institution name does not match the listed institution."
        )

    elif result["name_match"] == "similar_match":
        result["reasons"].append(
            "The claimed institution name is similar to a listed name. Manual review is recommended."
        )

    result["reasons"].append(
        "A listed domain does not authenticate the email sender. SPF, DKIM, and DMARC are not checked by this prototype."
    )

    return result

# SMS sender
 if sender_type in ["sms", "text", "message"]:
    official_sender = get_official_sender(
        sender_value,
        "sms"
    )

    if official_sender:
        result["sender_status"] = "listed_sender"
        result["institution"] = official_sender.get(
            "institution_name"
        )
        result["institution_en"] = official_sender.get(
            "institution_name_en"
        )
        result["institution_ar"] = official_sender.get(
            "institution_name_ar"
        )

        result["reasons"].append(
            "The sender ID is listed in the local database."
        )

        if claimed_institution:
            official_names = [
                name for name in [
                    result["institution"],
                    result["institution_en"],
                    result["institution_ar"]
                ] if name
            ]

            official_names.extend(
                item["alias"]
                for item in get_sender_aliases(
                    sender_value,
                    "sms"
                )
            )

            comparisons = [
                compare_institution_names(
                    claimed_institution,
                    name
                )
                for name in official_names
            ]

            if "exact_match" in comparisons:
                result["name_match"] = "exact_match"
            elif "similar_match" in comparisons:
                result["name_match"] = "similar_match"
            else:
                result["name_match"] = "no_match"

            if result["name_match"] == "no_match":
                result["reasons"].append(
                    "The claimed institution name does not match the listed sender."
                )

            elif result["name_match"] == "similar_match":result["reasons"].append(

                        "The claimed institution name is similar to a listed name."

                    )

            result["reasons"].append(

                "SMS sender IDs can be spoofed. A database match does not prove sender authenticity."

            )

        else:

            result["sender_status"] = "unlisted_sender"

            result["reasons"].append(

                "The SMS sender ID was not found in the local database."

            )

        return result

    result["sender_status"] = "unsupported_type"

    result["reasons"].append(

        "Unsupported sender type."

    )

    return result