"""
PDF text extraction utilities for the Proyecto Grafo.
"""
import os
from typing import Optional

# Check if PyMuPDF (fitz) is available
try:
    import fitz  # PyMuPDF
    HAS_FITZ = True
except ImportError:
    HAS_FITZ = False

def extract_text_from_pdf(path_pdf: str) -> str:
    """
    Extract text from a PDF file using PyMuPDF (fitz).
    
    Args:
        path_pdf: Path to the PDF file
        
    Returns:
        Extracted text as a single string
        
    Raises:
        RuntimeError: If PyMuPDF is not installed
        FileNotFoundError: If the PDF file doesn't exist
    """
    if not HAS_FITZ:
        raise RuntimeError(
            "PyMuPDF (fitz) not installed. Please install it with: pip install pymupdf"
        )
    
    if not os.path.exists(path_pdf):
        raise FileNotFoundError(f"PDF file not found: {path_pdf}")
    
    doc = fitz.open(path_pdf)
    text_parts = []
    
    for page in doc:
        text_parts.append(page.get_text("text") + "\n")
    
    return "".join(text_parts)

def get_sample_text() -> str:
    """
    Get the sample text from config.
    
    Returns:
        The sample text as a string
    """
    from .config import SAMPLE_TEXT
    return SAMPLE_TEXT

def load_text(input_path: Optional[str] = None) -> str:
    """
    Load text from a file or return sample text if no file is provided.
    
    Args:
        input_path: Optional path to a text or PDF file
        
    Returns:
        The loaded text as a string
    """
    if not input_path:
        return get_sample_text()
    
    if input_path.lower().endswith('.pdf'):
        if not HAS_FITZ:
            print("[!] PyMuPDF not available, using sample text instead.")
            return get_sample_text()
        try:
            return extract_text_from_pdf(input_path)
        except Exception as e:
            print(f"[!] Error reading PDF: {e}")
            print("[!] Using sample text instead.")
            return get_sample_text()
    
    # Assume it's a text file
    try:
        with open(input_path, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f"[!] Error reading text file: {e}")
        print("[!] Using sample text instead.")
        return get_sample_text()
