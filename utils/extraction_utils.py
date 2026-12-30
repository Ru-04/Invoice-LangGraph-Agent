import re


def extract_invoice_number(text: str) -> str | None:
    match = re.search(r"(Invoice Number|Invoice No\.?)\s*[:\-]?\s*(\S+)", text, re.IGNORECASE)
    return match.group(2) if match else None


def extract_supplier(text: str) -> str | None:
    lines = text.splitlines()
    for line in lines[:5]:  # supplier usually at top
        if any(word in line.lower() for word in ["ltd", "limited", "supplies", "trading"]):
            return line.strip()
    return None


def extract_po(text: str) -> str | None:
    text = re.sub(r"\r\n|\r", "\n", text)

    patterns = [
        r"(PO Reference|PO Number|Customer Ref|Order Ref)\s*[:\-]?\s*(PO-\d{4}-\d+)",
        r"(PO Reference|PO Number|Customer Ref|Order Ref)\s*[:\-]?\s*\n\s*(PO-\d{4}-\d+)",
        r"\b(PO-\d{4}-\d+)\b"
    ]

    for pattern in patterns:
        match = re.search(pattern, text, re.IGNORECASE)
        if match:
            return match.group(match.lastindex)

    return None


def extract_total(text: str) -> float | None:
    amount = r"\s*:?\s*£?\s*([\d,]+\.\d{2})"
    # A bare "Total" must start its line, so "Subtotal" and "Net Total" are skipped
    for label in (r"\b(?:Total Due|Amount Due)", r"^\s*(?:Grand )?Total"):
        match = re.search(label + amount, text, re.IGNORECASE | re.MULTILINE)
        if match:
            return float(match.group(1).replace(",", ""))
    return None


LINE_ITEM_PATTERN = re.compile(
    r"^(?P<description>.+?)\s+"
    r"(?P<quantity>\d+(?:\.\d+)?\s*(?:kg|L))\s+"
    r"£?\s*(?P<unit_price>[\d,]+\.\d{2})\s+"
    r"£?\s*(?P<total>[\d,]+\.\d{2})$",
    re.IGNORECASE,
)

# Item codes such as API-001, GPS-A101 or EC-M-440
ITEM_CODE_PATTERN = re.compile(r"\b[A-Z]{2,4}(?:-[A-Z])?-[A-Z]?\d{2,4}\b")


def extract_line_items(text: str) -> list:
    """
    Extracts line items from rows shaped like
    '<description> <quantity> <unit> <unit price> <line total>'.
    The item code may come before or after the description.
    """
    items = []

    for line in text.splitlines():
        match = LINE_ITEM_PATTERN.match(line.strip())
        if not match:
            continue

        item = match.groupdict()
        item["description"] = ITEM_CODE_PATTERN.sub("", item["description"]).strip()
        item["unit_price"] = item["unit_price"].replace(",", "")
        item["total"] = item["total"].replace(",", "")
        items.append(item)

    return items
