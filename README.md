# Invoice Reconciliation Agent (Multi-Agent System)

A prototype that checks supplier invoices (PDF) against purchase orders (POs), detects discrepancies and decides whether an invoice can be approved or needs a person to look at it. It is a LangGraph pipeline of rule-based agents and does not call an AI model.

## Achievements

- Accomplished automated PO matching, as measured by the correct PO found for all 4 digital sample invoices, by combining PO number lookup with a supplier-name fallback.
- Accomplished line-item price checking, as measured by all 15 line items read from the 4 digital sample invoices and the 10% overcharge on Invoice 4 being flagged, by parsing each item row and comparing it with the matched PO.
- Accomplished an end-to-end reconciliation workflow, as measured by 5 single-purpose stages that record their reasoning, by building a LangGraph pipeline with shared state.

## Key Objectives

- Automate invoice vs purchase order reconciliation
- Handle digital and scanned invoices
- Avoid unsafe auto-approvals
- Escalate uncertain cases to human review
- Demonstrate agent orchestration and decision logic

## Getting Started

Requirements:

- Python 3.10 or later
- [Tesseract OCR](https://github.com/tesseract-ocr/tesseract), needed for scanned invoices. The code expects it at `C:\Program Files\Tesseract-OCR\tesseract.exe`; change the path in `utils/ocr_utils.py` if yours differs.

Install and run from the project root (Windows PowerShell):

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirement.txt
.\.venv\Scripts\python.exe main.py
```

`main.py` processes one invoice and writes the full result to `output.json`. To process a different invoice, change `invoice_path` in `main.py`.

## Architecture

Each agent has a single responsibility and communicates through shared state.

```
Document Intelligence
        ↓
    Extraction
        ↓
     Matching
        ↓
   Discrepancy
        ↓
     Decision
```

## Project Structure

```
├── agents/
│   ├── doc_intelligence.py
│   ├── extraction_agent.py
│   ├── matching_agent.py
│   ├── discrepancy_agent.py
│   └── decision_agent.py
├── utils/
│   ├── ocr_utils.py
│   ├── extraction_utils.py
│   ├── matching_utils.py
│   ├── discrepancy_utils.py
│   ├── confidence.py
│   ├── logging_config.py
│   └── text_normalizer.py
├── data/
│   ├── invoices/             # 5 sample invoices
│   └── purchase_orders.json  # 20 sample purchase orders
├── graph/
│   └── workflow.py
├── main.py
├── output.json
├── requirement.txt
└── README.md
```

## Agent Responsibilities

### 1. Document Intelligence

Detects whether the invoice is digital or scanned and extracts the raw text.

- Uses pdfplumber for digital PDFs (confidence 0.95)
- Uses pytesseract OCR for scanned invoices (confidence 0.75)
- Sets confidence to 0.0 if the document cannot be processed

### 2. Extraction

Extracts invoice number, supplier, PO reference, line items and total amount. Missing fields do not stop the pipeline.

Line items are read from rows ending in quantity, unit (kg or L), unit price and line total.

### 3. Matching

- Exact PO number match (confidence 0.95)
- Otherwise, a fuzzy match on supplier name (60%) and total amount (40%) (confidence 0.78)
- No match (confidence 0.30)

Supplier names are normalized by removing legal suffixes, punctuation and case differences.

### 4. Discrepancy

- PO number missing, unknown or not found: human review, even if a likely PO is found by supplier and total
- Unit price differs from the PO by more than 5%: human review
- Unit price differs from the PO by more than 15%: escalate
- Quantity differs from the PO: human review

### 5. Decision

Returns `AUTO_APPROVE`, `HUMAN_REVIEW` or `ESCALATE_TO_HUMAN`. An invoice is auto-approved only if there are no discrepancies and the overall confidence is at least 0.85.

Overall confidence is the average of the document, extraction and matching scores.

## Sample Invoice Results

| Invoice | Result | Confidence | Why |
|---|---|---|---|
| 1. Baseline | `AUTO_APPROVE` | 0.90 | Exact PO match, no discrepancies |
| 2. Scanned | `HUMAN_REVIEW` | 0.37 | Tested without Tesseract installed, so the text could not be read. OCR results are not verified. |
| 3. Different format | `AUTO_APPROVE` | 0.90 | Exact PO match, no discrepancies |
| 4. Price trap | `HUMAN_REVIEW` | 0.90 | Ibuprofen billed at £88.00 against £80.00 on the PO (10% over) |
| 5. Missing PO | `HUMAN_REVIEW` | 0.84 | No PO number on the invoice, which always blocks auto-approval. PO-2024-005 is suggested by supplier and total. |

## Known Limitations

- The invoice total is used only for fuzzy matching; it is not checked against the PO total.
- Invoice number and supplier are not extracted correctly from every layout.
- The extraction confidence is fixed at 0.8, whether or not fields are missing.
- Line items with no matching description on the PO are skipped without a warning.
- `graph/workflow.py` is unused and fails on import; `main.py` builds the graph that runs.
- There are no automated tests.
