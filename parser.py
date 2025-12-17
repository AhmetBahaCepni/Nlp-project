import os
import re
from pypdf import PdfReader
from docx import Document

def extract_text_from_pdf(filepath):
    """
    Extracts text from a PDF file.
    """
    text = ""
    try:
        reader = PdfReader(filepath)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text += page_text + "\n"
    except Exception as e:
        print(f"Error reading PDF {filepath}: {e}")
    return text

def extract_text_from_docx(filepath):
    """
    Extracts text from a DOCX file.
    """
    text = ""
    try:
        doc = Document(filepath)
        for para in doc.paragraphs:
            text += para.text + "\n"
    except Exception as e:
        print(f"Error reading DOCX {filepath}: {e}")
    return text

def extract_text_from_txt(filepath):
    """
    Extracts text from a Text file.
    """
    try:
        with open(filepath, 'r', encoding='utf-8') as f:
            return f.read()
    except Exception as e:
        print(f"Error reading TXT {filepath}: {e}")
        return ""

def load_document(filepath):
    """
    Dispatcher to load document based on extension.
    """
    ext = os.path.splitext(filepath)[1].lower()
    if ext == ".pdf":
        return extract_text_from_pdf(filepath)
    elif ext == ".docx":
        return extract_text_from_docx(filepath)
    elif ext == ".txt":
        return extract_text_from_txt(filepath)
    else:
        # Fallback or error
        print(f"Unsupported file type: {ext}")
        return ""

def segment_text(text):
    """
    Splits text into clauses or paragraphs.
    Strategy:
    1. Split by double newlines (paragraphs).
    2. Optional: simple heuristic for numbered lists (e.g. "1. ", "2.1 ").
       For now, we'll stick to paragraph-based segmentation to avoid breaking sentences mid-way.
    """
    # Normalize newlines
    text = text.replace('\r\n', '\n').replace('\r', '\n')
    
    # Split by double newlines to get paragraphs
    # We also filter out empty strings
    segments = [s.strip() for s in text.split('\n\n') if s.strip()]
    
    # If a segment is very long, maybe we could split it by sentence, 
    # but legal clauses can be long long sentences.
    # Let's keep it simple: Paragraph = Clause candidate.
    
    # Further refinement: If we just have single newlines, sometimes that's a paragraph break in bad pdf extractions.
    # But usually double newline is safer.
    
    return segments

if __name__ == "__main__":
    # Test
    # Create a dummy file to test
    with open("test_contract.txt", "w", encoding="utf-8") as f:
        f.write("1. Confidentiality\n\nThis is a confidential agreement.\n\n2. Termination\n\nEither party may terminate.")
    
    text = load_document("test_contract.txt")
    print("--- Full Text ---")
    print(text)
    print("--- Segments ---")
    segs = segment_text(text)
    for i, s in enumerate(segs):
        print(f"[{i}] {s}")
    
    # Cleanup
    if os.path.exists("test_contract.txt"):
        os.remove("test_contract.txt")
