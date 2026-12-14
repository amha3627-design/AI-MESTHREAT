import re
import unicodedata
from difflib import SequenceMatcher

ARABIC_TRANSLATION = str.maketrans({
"أ": "ا",
"إ": "ا",
"آ": "ا",
"ٱ": "ا",
"ة": "ه",
"ى": "ي"
})

def normalize_text(text):
 if text is None:
  return ""

 text = str(text).strip().casefold()

# Remove Arabic diacritics
 text = "".join(
    char
    for char in text
    if unicodedata.category(char) != "Mn"
)

# Remove Arabic tatweel
 text = text.replace("ـ", "")

# Normalize common Arabic letter variations
 text = text.translate(ARABIC_TRANSLATION)

# Replace punctuation and symbols with spaces
 text = re.sub(r"[^\w\s]", " ", text)

# Normalize whitespace
 text = re.sub(r"\s+", " ", text).strip()

 return text

def compare_institution_names(first_name, second_name):
 first = normalize_text(first_name)
 second = normalize_text(second_name)

 if not first or not second:
    return "no_match"

 if first == second:
    return "exact_match"

 similarity = SequenceMatcher(
    None,
    first,
    second
).ratio()

 if min(len(first), len(second)) >= 5 and similarity >= 0.90:
    return "similar_match"

 return "no_match"

def find_best_name_match(user_name, official_names):
 if not user_name:
  return {
 "status": "not_checked",
 "matched_name": None,
 "similarity": 0
}

 normalized_user = normalize_text(user_name)

 best_name = None
 best_score = 0

 for official_name in official_names:
    normalized_official = normalize_text(official_name)

    if not normalized_official:
        continue

    score = SequenceMatcher(
        None,
        normalized_user,
        normalized_official
    ).ratio()

    if score > best_score:
        best_score = score
        best_name = official_name

 if best_score == 1:
    status = "exact_match"
 elif best_score >= 0.90 and len(normalized_user) >= 5:
    status = "similar_match"
 else:
    status = "no_match"

 return {
    "status": status,
    "matched_name": best_name,
    "similarity": round(best_score, 3)
}