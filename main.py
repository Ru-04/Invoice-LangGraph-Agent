from langgraph.graph import StateGraph

from agents.doc_intelligence import document_intelligence_agent
from agents.extraction_agent import extraction_agent
from agents.matching_agent import matching_agent
from agents.discrepancy_agent import discrepancy_agent
from agents.decision_agent import decision_agent
from utils.logging_config import setup_logging
setup_logging()


def build_graph():
    graph = StateGraph(dict)

    graph.add_node("doc", document_intelligence_agent)
    graph.add_node("extract", extraction_agent)
    graph.add_node("match", matching_agent)
    graph.add_node("discrepancy", discrepancy_agent)
    graph.add_node("decision", decision_agent)

    graph.set_entry_point("doc")

    graph.add_edge("doc", "extract")
    graph.add_edge("extract", "match")
    graph.add_edge("match", "discrepancy")
    graph.add_edge("discrepancy", "decision")

    return graph.compile()


if __name__ == "__main__":
    app = build_graph()

    state = {
        "invoice_path": "data/invoices/Invoice_5_Missing_POA.pdf",
        "raw_text": None,
        "extracted_data": {},
        "po_match": None,
        "discrepancies": [],
        "final_decision": None,
        "confidence_scores": {},
        "agent_reasoning": []
    }

    result = app.invoke(state)

    import json
    with open("output.json", "w") as f:
        json.dump(result, f, indent=2)

    print("Final Decision:", result["final_decision"])
    print("Overall Confidence:", result["overall_confidence"])
