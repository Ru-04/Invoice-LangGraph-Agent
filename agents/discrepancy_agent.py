import logging
from utils.discrepancy_utils import price_diff, quantity_diff
from utils.matching_utils import normalize_po

logger = logging.getLogger("AGENT.Discrepancy")

PRICE_REVIEW_THRESHOLD = 5.0
PRICE_ESCALATE_THRESHOLD = 15.0


def discrepancy_agent(state: dict) -> dict:
    discrepancies = []

    extracted = state.get("extracted_data", {})
    line_items = extracted.get("line_items", [])
    po_reference = extracted.get("po_reference")
    po_match = state.get("po_match")

    logger.info("[AGENT:Discrepancy] Starting discrepancy analysis")

    # ---------- PO MISSING OR INVALID ----------
    # A PO found by supplier/total similarity does not replace a valid PO reference
    reason = None
    if not po_reference:
        reason = "PO reference missing"
    elif not po_match or normalize_po(po_reference) != normalize_po(po_match["po_number"]):
        reason = "PO reference invalid or not found"

    if reason:
        logger.warning(f"[AGENT:Discrepancy] {reason}")

        discrepancies.append({
            "type": "missing_po",
            "severity": "medium",
            "recommended_action": "HUMAN_REVIEW",
            "description": reason
        })
        state["agent_reasoning"].append(reason)

    # ---------- LINE ITEM COMPARISON ----------
    # Still compare against a likely PO, so the reviewer sees price and quantity issues
    po_items = po_match.get("line_items", []) if po_match else []

    for item in line_items:
        item_name = item.get("description", "UNKNOWN_ITEM")

        matched_po_item = next(
            (p for p in po_items if item_name.lower() in p.get("description", "").lower()),
            None
        )

        if not matched_po_item:
            continue

        # ---------- PRICE CHECK ----------
        if price_diff(item, matched_po_item):
            invoice_price = float(item["unit_price"])
            po_price = float(matched_po_item["unit_price"])
            variance_percent = abs(invoice_price - po_price) / po_price * 100

            if variance_percent > PRICE_REVIEW_THRESHOLD:
                severity = "high" if variance_percent > PRICE_ESCALATE_THRESHOLD else "medium"
                action = "ESCALATE_TO_HUMAN" if severity == "high" else "HUMAN_REVIEW"

                discrepancies.append({
                    "type": "price_mismatch",
                    "item": item_name,
                    "invoice_price": invoice_price,
                    "po_price": po_price,
                    "variance_percent": round(variance_percent, 2),
                    "severity": severity,
                    "recommended_action": action
                })

        # ---------- QUANTITY CHECK ----------
        if quantity_diff(item, matched_po_item):
            discrepancies.append({
                "type": "quantity_mismatch",
                "item": item_name,
                "invoice_qty": item.get("quantity"),
                "po_qty": matched_po_item.get("quantity"),
                "severity": "medium",
                "recommended_action": "HUMAN_REVIEW"
            })

    state["discrepancies"] = discrepancies
    state["agent_reasoning"].append(
        f"Discrepancy analysis completed: {len(discrepancies)} issue(s) detected"
    )

    logger.info(
        f"[AGENT:Discrepancy] Analysis completed | total_discrepancies={len(discrepancies)}"
    )

    return state
