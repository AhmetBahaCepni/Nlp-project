import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import numpy as np
import argparse
from pypdf import PdfReader
import os

# -----------------------------------------------------------
# Load model + tokenizer
# -----------------------------------------------------------

MODEL_DIR = "./legal_clause_model"   # Use the fine-tuned model

tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_DIR)

if torch.cuda.is_available():
    device = torch.device("cuda")
    print("Using CUDA GPU")
elif torch.backends.mps.is_available():
    device = torch.device("mps")
    print("Using Apple MPS")
else:
    device = torch.device("cpu")
    print("Using CPU")

model.to(device)
model.eval()


# -----------------------------------------------------------
# Inference function
# -----------------------------------------------------------

def predict_clause(text, threshold=0.60):
    """
    Returns predicted label and confidence if above threshold.
    Else returns 'no_label'.
    """

    # Tokenize input text
    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=256,
    ).to(device)

    # Disable gradient computation
    with torch.no_grad():
        outputs = model(**inputs)
        logits = outputs.logits[0]      # (num_labels,)
        probs = torch.softmax(logits, dim=-1)

    # Convert to numpy for easier handling
    probs = probs.cpu().numpy()

    # Get predicted class and its confidence
    pred_id = int(np.argmax(probs))
    confidence = float(probs[pred_id])

    # Apply threshold
    if confidence < threshold:
        return {
            "label": "no_label",
            "confidence": confidence,
            "predicted_index": pred_id,
        }

    # Map numeric ID → label string
    label = model.config.id2label[pred_id]

    return {
        "label": label,
        "confidence": confidence,
        "predicted_index": pred_id,
    }

def process_pdf(pdf_path, threshold=0.60):
    """
    Reads a PDF, splits text into segments, runs inference,
    and prints labels above the threshold.
    """
    if not os.path.exists(pdf_path):
        print(f"Error: File not found at {pdf_path}")
        return

    try:
        reader = PdfReader(pdf_path)
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return

    print(f"Processing PDF: {pdf_path}")
    print(f"Total Pages: {len(reader.pages)}")
    print("-" * 50)

    found_any = False

    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text()
        if not text:
            continue
        
        # Simple splitting strategy: split by newlines. 
        # For more complex docs, a sentence splitter (like NLTK or Spacy) is better.
        lines = text.split('\n')

        for line in lines:
            line = line.strip()
            # Skip very short lines/garbage
            if len(line) < 20:
                continue

            result = predict_clause(line, threshold=threshold)
            
            if result["label"] != "no_label":
                found_any = True
                print(f"[Page {page_num}] Label: {result['label']} (Conf: {result['confidence']:.4f})")
                print(f"Text: \"{line}\"")
                print("-" * 50)

    if not found_any:
        print("No clauses found above the specified threshold.")


# -----------------------------------------------------------
# Test / Example
# -----------------------------------------------------------

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Legal Clause Inference on PDF")
    parser.add_argument("pdf_path", type=str, help="Path to the contract PDF file")
    parser.add_argument("--threshold", type=float, default=0.60, help="Confidence threshold (default: 0.60)")
    
    args = parser.parse_args()

    process_pdf(args.pdf_path, threshold=args.threshold)