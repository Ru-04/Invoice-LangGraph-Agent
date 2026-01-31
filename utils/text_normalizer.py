import re


def normalize_text(text: str) -> str:
    """
    Normalizes extracted text for consistent downstream processing.
    """
    text = text.lower()
    text = re.sub(r"\s+", " ", text)
    text = text.replace("£", "")
    return text.strip()
