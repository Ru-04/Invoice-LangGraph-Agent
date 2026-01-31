import json
import re
from difflib import SequenceMatcher
from pathlib import Path
from copy import deepcopy

# -------------------- CONFIG --------------------
PO_FILE = Path("data/purchase_orders.json")


# -------------------- LOAD PO DATA --------------------
def load_pos() -> list[dict]:
    with open(PO_FILE, "r", encoding="utf-8") as f:
        data = json.load(f)
        return data["purchase_orders"]


# -------------------- NORMALIZATION --------------------
def normalize_po(po: str) -> str:
    """
    Normalizes PO numbers by removing special characters
    and forcing uppercase.
    Example: 'PO-123 45' -> 'PO12345'
    """
    if not po:
        return ""
    return re.sub(r"[^A-Za-z0-9]", "", po).upper()


def normalize_supplier(name: str) -> str:
    """
    Normalizes supplier names to improve fuzzy matching.
    Example:
    'EuroChem Trading Ltd.' -> 'eurochem trading'
    """
    if not name:
        return ""

    name = name.lower()

    # remove legal suffixes
    name = re.sub(
        r"\b(ltd|limited|co|company|corp|corporation)\b",
        "",
        name
    )

    # remove punctuation & extra spaces
    name = re.sub(r"[^a-z0-9\s]", "", name)
    name = re.sub(r"\s+", " ", name)

    return name.strip()


# -------------------- EXACT PO MATCH --------------------
def exact_po_match(po_number: str) -> dict | None:
    if not po_number:
        return None

    normalized_invoice_po = normalize_po(po_number)
    pos = load_pos()

    for po in pos:
        if normalize_po(po.get("po_number")) == normalized_invoice_po:
            return deepcopy(po)

    return None


# -------------------- STRING SIMILARITY --------------------
def similarity(a: str, b: str) -> float:
    return SequenceMatcher(None, a.lower(), b.lower()).ratio()


# -------------------- FUZZY PO MATCH --------------------
def fuzzy_po_match(invoice_data: dict) -> dict | None:
    pos = load_pos()

    best_match = None
    best_score = 0.0

    for po in pos:
        score = 0.0

        # ---------- SUPPLIER SIMILARITY (60%) ----------
        if invoice_data.get("supplier") and po.get("supplier"):
            invoice_supplier = normalize_supplier(
                invoice_data["supplier"]
            )
            po_supplier = normalize_supplier(
                po["supplier"]
            )

            score += similarity(
                invoice_supplier,
                po_supplier
            ) * 0.6

        # ---------- TOTAL SIMILARITY (40%) ----------
        if invoice_data.get("total") and po.get("total"):
            try:
                diff = abs(
                    invoice_data["total"] - po["total"]
                )
                score += max(
                    0,
                    1 - diff / po["total"]
                ) * 0.4
            except ZeroDivisionError:
                pass

        if score > best_score:
            best_score = score
            best_match = deepcopy(po)

    return best_match if best_score >= 0.6 else None
