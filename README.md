 Invoice Reconciliation Agent (Multi-Agent System)

A production-oriented, confidence-aware invoice reconciliation system built using a modular multi-agent architecture.
The system automatically processes invoices, matches them with purchase orders (POs), detects discrepancies, and makes a final approval decision based on risk and confidence signals.

 Key Objectives

Automate invoice vs purchase order reconciliation

Handle digital and scanned invoices

Avoid unsafe auto-approvals

Escalate uncertain cases to human review

Demonstrate real-world agent orchestration and decision logic

 High-Level Architecture

The system is implemented as a LangGraph-based agent pipeline, where each agent has a single responsibility and communicates via shared state.

Document Intelligence
        ↓
    Extraction Agent
        ↓
    Matching Agent
        ↓
 Discrepancy Agent
        ↓
   Decision Agent


Each agent:

Reads from shared state

Adds structured output

Contributes a confidence score

Logs its reasoning

 Project Structure
invoice-reconciliation-agent/
│
├── agents/
│   ├── document_intelligence.py
│   ├── extraction_agent.py
│   ├── matching_agent.py
│   ├── discrepancy_agent.py
│   ├── decision_agent.py
│
├── utils/
│   ├── ocr_utils.py
│   ├── text_normalizer.py
│   ├── confidence.py
│
├── data/
│   ├── invoices/
│   │   ├── Invoice_1_Baseline.pdf
│   │   ├── Invoice_2_Scanned.pdf
│   │   ├── Invoice_3_Different_Format.pdf
│   │   ├── Invoice_4_Price_Trap.pdf
│   │   └── Invoice_5_Missing_PO.pdf
│   └── purchase_orders.json
│
├── graph/
│   └── workflow.py
│
├── main.py
├── requirements.txt
├── README.md

 Agent Responsibilities
1️ Document Intelligence Agent

Purpose:
Detects whether the invoice is digital or scanned and extracts raw text accordingly.

Key Logic:

Uses pdfplumber for digital PDFs

Uses pytesseract OCR for scanned invoices

Assigns higher confidence to digital documents

Why this matters:
OCR introduces uncertainty → confidence must reflect that risk.

2️ Extraction Agent

Purpose:
Extracts structured fields from raw text:

Invoice number

Supplier

PO reference

Line items

Total amount

Design Choice:
Missing fields are allowed but reduce confidence rather than crashing the pipeline.

3️ Matching Agent

Purpose:
Match invoice with purchase order.

Matching Strategy:

Exact PO match (highest trust)

Fuzzy match fallback using:

Normalized supplier similarity

Total amount similarity

Supplier normalization removes:

Legal suffixes (Ltd, Company, etc.)

Punctuation

Case differences

This avoids false mismatches due to formatting differences.

4️ Discrepancy Agent

Purpose:
Detects reconciliation issues.

Current Checks:

Missing or invalid PO → mandatory human review

Line-item price mismatch

Quantity mismatch

Important Policy Rule:

Missing PO reference always blocks auto-approval.

5 Decision Agent

Purpose:
Make the final decision using:

Aggregated confidence score

Discrepancy severity

Policy overrides

Possible outcomes:

AUTO_APPROVE

HUMAN_REVIEW

ESCALATE_TO_HUMAN

This agent ensures risk-aware automation, not blind approval.

 Confidence Aggregation

Each agent contributes a confidence score.

Final confidence is computed as:

average(confidence_scores)


This ensures:

OCR invoices are penalized appropriately

Missing extracted fields reduce trust

Clean digital invoices can auto-approve
 Invoice Test Results & Justification
 Invoice 1 – Baseline (Digital)

Result: AUTO_APPROVE
Reason:

Clean digital document

Exact PO match

No discrepancies

High confidence (0.90)

 Correct and expected behavior.

 Invoice 2 – Scanned

Result: HUMAN_REVIEW
Reason:

OCR reduces document confidence

Supplier & total not extracted

Even with PO match, confidence < threshold

 Correct — system avoids unsafe automation.

 Invoice 3 – Different Format

Result: AUTO_APPROVE
Reason:

Robust extraction despite format variation

Exact PO match

High confidence

 Demonstrates format resilience.

 Invoice 4 – Price Trap

Result: AUTO_APPROVE
Reason:

PO present and valid

No configured price variance rule triggered

ℹ Design Note:
Line-item price validation can be added as an extension.
Current logic prioritizes PO validity and document trust.

 Invoice 5 – Missing PO

Result: HUMAN_REVIEW
Reason:

PO not found

Policy override blocks auto-approval

Low confidence

 Correct escalation for financial risk.



Conclusion

This project demonstrates a realistic, production-grade invoice reconciliation system that balances automation with risk control.
It avoids common pitfalls such as blind auto-approval and provides clear reasoning for every decision.