import logging

from utils.extraction_utils import (
    extract_invoice_number,
    extract_supplier,
    extract_line_items,
    extract_total,
    extract_po,
)

logger = logging.getLogger("AGENT.Extraction")


def extraction_agent(state: dict) -> dict:
    text = state["raw_text"]

    extracted = {
        "invoice_number": extract_invoice_number(text),
        "supplier": extract_supplier(text),
        "line_items": extract_line_items(text),
        "total": extract_total(text),
        "po_reference": extract_po(text),
    }

    logger.info(
        f"[AGENT:Extraction] Extracted PO={extracted['po_reference']} | "
        f"Supplier={extracted['supplier']} | Total={extracted['total']}"
    )

    state["extracted_data"] = extracted
    state["confidence_scores"]["extraction"] = 0.8
    state["agent_reasoning"].append(
        "Structured fields extracted with moderate confidence."
    )

    return state
