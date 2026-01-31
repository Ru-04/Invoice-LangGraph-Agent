import logging
from utils.matching_utils import exact_po_match, fuzzy_po_match
from utils.matching_utils import normalize_po

logger = logging.getLogger("AGENT.Matching")

def matching_agent(state: dict) -> dict:
    logger.info("[AGENT:Matching] Starting PO matching")

    data = state.get("extracted_data", {})
    po_ref_raw = data.get("po_reference")

    state["agent_reasoning"].append(
        f"Extracted PO reference (raw): {po_ref_raw}"
    )

    match = None
    confidence = 0.0
    method = "none"

    # ---------- NORMALIZE PO ----------
    po_ref = normalize_po(po_ref_raw) if po_ref_raw else None

    state["agent_reasoning"].append(
        f"Normalized PO reference: {po_ref}"
    )

    # ---------- TRY EXACT MATCH ----------
    if po_ref:
        match = exact_po_match(po_ref)
        if match:
            confidence = 0.95
            method = "exact_po"
            logger.info("[AGENT:Matching] Exact PO match found")
        else:
            logger.warning(
                "[AGENT:Matching] Exact PO match failed — attempting fuzzy match"
            )

    # ---------- FALLBACK TO FUZZY ----------
    if not match:
        match = fuzzy_po_match(data)
        if match:
            confidence = 0.78
            method = "fuzzy_match"
            logger.info("[AGENT:Matching] Fuzzy PO match successful")
        else:
            confidence = 0.30
            method = "no_match"
            logger.warning("[AGENT:Matching] No PO match found")

    # ---------- STATE UPDATE ----------
    state["po_match"] = match
    state["confidence_scores"]["matching"] = confidence

    state["agent_reasoning"].append(
        f"PO matched using {method} with confidence {confidence}"
    )

    return state
