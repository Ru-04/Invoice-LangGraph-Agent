import os
import shutil

import pdfplumber
import pytesseract
from PIL import Image
import cv2
import numpy as np
import pytesseract


# TESSERACT_CMD overrides; otherwise use tesseract from PATH, then the default Windows install path.
pytesseract.pytesseract.tesseract_cmd = (
    os.getenv("TESSERACT_CMD")
    or shutil.which("tesseract")
    or r"C:\Program Files\Tesseract-OCR\tesseract.exe"
)
def is_scanned(pdf_path: str) -> bool:
    
    try:
        with pdfplumber.open(pdf_path) as pdf:
            first_page = pdf.pages[0]
            text = first_page.extract_text()
            return text is None or len(text.strip()) < 20
    except Exception:
        return True


def extract_text(pdf_path: str) -> str:
    
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    return text


def run_ocr(pdf_path: str) -> str:
    
    text = ""
    with pdfplumber.open(pdf_path) as pdf:
        for page in pdf.pages:
            image = page.to_image(resolution=300).original
            image = cv2.cvtColor(np.array(image), cv2.COLOR_RGB2GRAY)
            text += pytesseract.image_to_string(image)
    return text
