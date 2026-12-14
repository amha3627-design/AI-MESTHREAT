def assess_risk(message_result, sender_result):
 score = 0
 reasons = []

# Message indicators
 matched_keywords = message_result.get(
    "matched_keywords", []
)

 if matched_keywords:
    score += min(30, len(matched_keywords) * 10)
    reasons.append(
        "Suspicious words or phrases were detected."
    )

 if message_result.get("urgency_detected"):
    score += 15
    reasons.append(
        "The message uses urgency or pressure language."
    )

 if message_result.get("credential_detected"):
    score += 20
    reasons.append(
        "The message mentions passwords or sensitive financial information."
    )

# Link indicators
 for link in message_result.get("links", []):
    link_result = link.get("result", {})
    status = link_result.get("status")

    if status == "unverified":
        score += 15
        reasons.append(
            "A link domain is not listed in the local database."
        )

    elif status == "invalid":
        score += 10
        reasons.append(
            "A link could not be parsed correctly."
        )

# Sender indicators
 sender_status = sender_result.get(
    "sender_status"
)

 if sender_status in [
    "unverified_domain",
    "unlisted_sender"
]:
    score += 15
    reasons.append(
        "The sender is not listed in the local database."
    )

 elif sender_status in ["invalid", "unsupported_type"]:
    score += 15
    reasons.append(
        "The sender information is invalid or unsupported."
    )

 name_match = sender_result.get("name_match")

 if name_match == "no_match":
    score += 25
    reasons.append(
        "The claimed institution does not match the listed institution."
    )

 elif name_match == "similar_match":
    score += 10
    reasons.append(
        "The claimed institution name is only a similar match."
    )

# Keep score in range
 score = min(100, max(0, score))

 if score >= 60:
    risk_level = "High"
    recommendation = (
        "High-risk indicators were detected. Do not open links "
        "or provide sensitive information. Verify the message "
        "through the institution's independently obtained official channel."
    )

 elif score >= 30:
    risk_level = "Medium"
    recommendation = (
        "Some suspicious indicators were detected. Review the "
        "sender and links carefully before taking any action."
    )

 else:
    risk_level = "Low"
    recommendation = (
        "Few suspicious indicators were detected by the current rules. "
        "This does not guarantee that the message is safe."
    )

 return {
    "risk_score": score,
    "risk_level": risk_level,
    "recommendation": recommendation,
    "reasons": reasons
}