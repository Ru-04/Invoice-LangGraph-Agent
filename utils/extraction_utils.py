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
    match = re.search(r"(Total Due|Amount Due|Total)\s*[:£]?\s*([\d,]+\.\d{2})", text, re.IGNORECASE)
    if match:
        return float(match.group(2).replace(",", ""))
    return None


def extract_line_items(text: str) -> list:
  
    items = []
    lines = text.splitlines()

    for line in lines:
        if re.search(r"\d+\s*kg", line.lower()) and "£" in line:
            parts = re.split(r"\s{2,}", line)
            if len(parts) >= 4:
                items.append({
                    "description": parts[0].strip(),
                    "quantity": parts[-3].strip(),
                    "unit_price": parts[-2].replace("£", "").strip(),
                    "total": parts[-1].replace("£", "").strip()
                })

    return items
