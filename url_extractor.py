import re

URL_PATTERN = re.compile(
r"""(?i)\b(?:https?://|www.)[^\s<>"']+"""
)

def extract_urls(message):
    if not message:
     return []

    matches = URL_PATTERN.findall(message)

    cleaned_urls = []

    for url in matches:
        url = url.rstrip(".,!?;:)]}»،؛")

        if url and url not in cleaned_urls:
            cleaned_urls.append(url)

    return cleaned_urls