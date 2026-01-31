from typing import TypedDict, List, Optional
from langgraph.graph import StateGraph
from agents import doc_intelligence
from agents import extraction_agent
from agents import matching_agent
from agents import discrepancy_agent
from agents import decision_agent

class InvoiceState(TypedDict):
    invoice_path: str
    raw_text: Optional[str]
    extracted_data: Optional[dict]
    po_match: Optional[dict]
    discrepancies: List[dict]
    final_decision: Optional[str]
    confidence_scores: dict
    agent_reasoning: List[str]

workflow = StateGraph(InvoiceState)

workflow.add_node("document", doc_intelligence)
workflow.add_node("extract", extraction_agent)
workflow.add_node("match", matching_agent)
workflow.add_node("discrepancy", discrepancy_agent)
workflow.add_node("decision", decision_agent)

workflow.set_entry_point("document")
workflow.add_edge("document", "extract")
workflow.add_edge("extract", "match")
workflow.add_edge("match", "discrepancy")
workflow.add_edge("discrepancy", "decision")

app = workflow.compile()
