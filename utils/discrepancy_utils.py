def price_diff(invoice_item: dict, po_item: dict, tolerance: float = 0.05) -> bool:
    """
    Checks if price difference exceeds tolerance (default 5%).
    """
    try:
        invoice_price = float(invoice_item["unit_price"])
        po_price = float(po_item["unit_price"])
        diff_ratio = abs(invoice_price - po_price) / po_price
        return diff_ratio > tolerance
    except Exception:
        return True


def quantity_diff(invoice_item: dict, po_item: dict) -> bool:
    try:
        return float(invoice_item["quantity"].split()[0]) != float(po_item["quantity"])
    except Exception:
        return True
