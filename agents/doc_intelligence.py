import logging
from utils.ocr_utils import is_scanned, run_ocr, extract_text

logger = logging.getLogger("AGENT.DocumentIntelligence")


def document_intelligence_agent(state: dict) -> dict:
    invoice_path = state["invoice_path"]

    logger.info(f"Processing invoice: {invoice_path}")

    try:
        if is_scanned(invoice_path):
            logger.info("Invoice detected as SCANNED — invoking OCR")
            text = run_ocr(invoice_path)
            quality = "scanned"
            confidence = 0.75
        else:
            logger.info("Invoice detected as DIGITAL — extracting text")
            text = extract_text(invoice_path)
            quality = "digital"
            confidence = 0.95

        state["raw_text"] = text
        state["confidence_scores"]["document"] = confidence
        state["agent_reasoning"].append(
            f"Document classified as {quality} with confidence {confidence}"
        )

        logger.info(
            f"Document intelligence completed | Type={quality} | Confidence={confidence}"
        )

    except Exception:
        logger.exception("Document intelligence agent failed")

        state["raw_text"] = ""
        state["confidence_scores"]["document"] = 0.0
        state["agent_reasoning"].append(
            "Document intelligence failed due to processing error"
        )

    return state
