import logging
from utils.confidence import aggregate_confidence

logger = logging.getLogger("AGENT.Decision")


def decision_agent(state: dict) -> dict:
    logger.info("[AGENT:Decision] Starting final decision evaluation")

    # ---------- AGGREGATE CONFIDENCE ----------
    overall_confidence = aggregate_confidence(state.get("confidence_scores", {}))
    discrepancies = state.get("discrepancies", [])

    # ---------- POLICY OVERRIDE: MISSING PO ----------
    # An escalation outranks this rule and is handled below
    escalate = any(d.get("recommended_action") == "ESCALATE_TO_HUMAN" for d in discrepancies)
    for d in discrepancies:
        if d.get("type") == "missing_po" and not escalate:
            decision = "HUMAN_REVIEW"

            logger.info(
                "[AGENT:Decision] Missing PO reference forces human review"
            )

            state["final_decision"] = decision
            state["overall_confidence"] = overall_confidence
            state["agent_reasoning"].append(
                "Invoice missing PO reference — auto-approval blocked per policy"
            )

            return state

    # ---------- HARD RISK CHECKS ----------
    for d in discrepancies:
        if d.get("recommended_action") == "ESCALATE_TO_HUMAN":
            decision = "ESCALATE_TO_HUMAN"

            logger.error(
                "[AGENT:Decision] Escalation triggered | "
                f"type={d.get('type')} | severity={d.get('severity')}"
            )
            break
    else:
        # ---------- MEDIUM RISK ----------
        if discrepancies:
            decision = "HUMAN_REVIEW"

            logger.info(
                "[AGENT:Decision] Human review required due to detected discrepancies"
            )

        # ---------- NO DISCREPANCIES ----------
        elif overall_confidence >= 0.85:
            decision = "AUTO_APPROVE"

            logger.info(
                "[AGENT:Decision] All reconciliation checks passed – auto-approval granted"
            )

        else:
            decision = "HUMAN_REVIEW"

            logger.info(
                "[AGENT:Decision] Confidence below threshold – human review required"
            )

    # ---------- FINAL DECISION LOG ----------
    logger.info(
        f"[AGENT:Decision] Final decision={decision} | "
        f"overall_confidence={overall_confidence:.2f}"
    )

    # ---------- STATE UPDATE ----------
    state["final_decision"] = decision
    state["overall_confidence"] = overall_confidence

    state["agent_reasoning"].append(
        f"Final decision {decision} based on risk signals and confidence {overall_confidence:.2f}"
    )

    return state
