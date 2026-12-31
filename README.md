# Invoice Reconciliation Agent

## Overview

Checks supplier invoices (PDF) against purchase orders and decides whether each one can be approved or needs a person to look at it. It is a LangGraph pipeline of five rule-based steps; it does not call a language model. The design leans towards caution: anything uncertain goes to human review.

## Features

- Reads digital PDFs with pdfplumber and scanned ones with Tesseract OCR
- Extracts invoice number, supplier, PO reference, line items and total
- Matches to a purchase order by PO number, or by supplier name and total
- Flags price differences, quantity differences and missing or unknown PO numbers
- Returns `AUTO_APPROVE`, `HUMAN_REVIEW` or `ESCALATE_TO_HUMAN`, with the reasoning of each step

## Technology stack

Python, LangGraph, pdfplumber, pytesseract, Pillow, OpenCV, rapidfuzz, python-dateutil and Pydantic.

## Architecture

```mermaid
flowchart LR
    PDF[Invoice PDF] --> D[Document reading] --> E[Extraction] --> M[PO matching] --> C[Discrepancy check] --> A[Decision]
    PO[(purchase_orders.json)] --> M
```

The steps share one state object.

| Step | Rules |
|---|---|
| Document reading | Text layer if present (confidence 0.95), otherwise OCR (0.75), 0.0 if unreadable |
| Extraction | Line items are rows ending in quantity, unit (kg or L), unit price and line total |
| Matching | Exact PO number (0.95); else fuzzy supplier name 60% and total 40% (0.78); else no match (0.30) |
| Discrepancy | Unit price over 5% off: review. Over 15%: escalate. Quantity differs: review. PO number missing or unknown: review |
| Decision | Auto-approve only with no discrepancies and average confidence of at least 0.85 |

## Project structure

```text
agents/                    one file per pipeline step
utils/                     OCR, parsing, matching, scoring, logging
data/invoices/             5 sample invoices
data/purchase_orders.json  20 sample purchase orders
main.py                    builds and runs the graph
output.json                result of the last run
requirement.txt
```

## Installation

Needs Python 3.10 or later. Scanned invoices also need [Tesseract OCR](https://github.com/tesseract-ocr/tesseract); it is found through the `TESSERACT_CMD` variable, your `PATH`, or the default Windows install folder.

```bash
git clone https://github.com/Ru-04/Invoice-LangGraph-Agent.git
cd Invoice-LangGraph-Agent
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirement.txt
```

Create your own environment as above and ignore the committed `venv/` folder.

## Running

```bash
python main.py
```

It processes one invoice and writes the full result to `output.json`. Change `invoice_path` in `main.py` to try another.

## Results

| Invoice | Decision | Confidence | Why |
|---|---|---|---|
| 1. Baseline | `AUTO_APPROVE` | 0.90 | Exact PO match, no discrepancies |
| 2. Scanned | `HUMAN_REVIEW` | 0.83 | No line items were read from the OCR text, so prices were not checked |
| 3. Different format | `AUTO_APPROVE` | 0.90 | Exact PO match; the invoice number and supplier were not extracted correctly |
| 4. Price trap | `HUMAN_REVIEW` | 0.90 | Ibuprofen billed at £88.00 against £80.00 on the PO (10% over) |
| 5. Missing PO | `HUMAN_REVIEW` | 0.84 | No PO number; PO-2024-005 suggested from supplier and total |

The correct PO was found for all 4 typed invoices and all 15 of their line items were read.

## Testing

There are no automated tests. The results above come from running the five sample invoices.

## Limitations

- Only tried on five sample invoices. Other layouts, especially other line-item formats and units, are likely to need new parsing rules.
- Weak on scanned input: see invoice 2.
- The invoice total is used for fuzzy matching but not checked against the PO total.
- Extraction confidence is fixed at 0.8 even when fields are missing.
- Lines with no matching description on the PO are skipped without a warning.
- `graph/workflow.py` is unused and fails on import; `main.py` builds the graph that runs.

## Future improvements

- Block auto-approval when a required field or all line items are missing.
- Check totals and report unmatched lines.
- Take the invoice path as a command-line argument.
- Add tests around the sample invoices.

## Author

GitHub: https://github.com/Ru-04
