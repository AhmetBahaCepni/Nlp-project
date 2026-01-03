import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import numpy as np
import argparse
from pypdf import PdfReader
import os
import spacy

try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("[SETUP] Downloading spaCy English model...")
    import subprocess
    subprocess.run(["python", "-m", "spacy", "download", "en_core_web_sm"], check=True)
    nlp = spacy.load("en_core_web_sm")


MODEL_DIR = "Acepni/legalCMP"   # Use the fine-tuned model from Hugging Face

tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR, subfolder="legal_clause_model")
model = AutoModelForSequenceClassification.from_pretrained(MODEL_DIR, subfolder="legal_clause_model")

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



def predict_clause(text, threshold=0.50):
    """
    Returns predicted label and confidence if above threshold.
    Else returns 'no_label'.
    """

    inputs = tokenizer(
        text,
        return_tensors="pt",
        truncation=True,
        padding=True,
        max_length=256,
    ).to(device)

    with torch.no_grad():
        outputs = model(**inputs)
        logits = outputs.logits[0]      # (num_labels,)
        probs = torch.softmax(logits, dim=-1)

    probs = probs.cpu().numpy()

    top_3_indices = np.argsort(probs)[-3:][::-1]  # Top 3 indices in descending order
    top_3_info = [
        {"label": model.config.id2label[int(idx)], "confidence": float(probs[idx])}
        for idx in top_3_indices
    ]

    pred_id = int(np.argmax(probs))
    confidence = float(probs[pred_id])

    if confidence < threshold:
        return {
            "label": "no_label",
            "confidence": confidence,
            "predicted_index": pred_id,
            "top_3": top_3_info
        }

    label = model.config.id2label[pred_id]

    return {
        "label": label,
        "confidence": confidence,
        "predicted_index": pred_id,
        "top_3": top_3_info
    }
    

def dual_pass_inference(pdf_path, scan_threshold=0.40, verify_threshold=0.50, window_size=3):
    """
    Sentence-based inference pipeline for PDFs using spaCy.
    Since spaCy provides semantically complete sentences, no windowing needed.
    
    Returns: List of dicts [{'page': int, 'label': str, 'confidence': float, 'text': str}, ...]
    """
    if not os.path.exists(pdf_path):
        print(f"Error: File not found at {pdf_path}")
        return []

    try:
        reader = PdfReader(pdf_path)
    except Exception as e:
        print(f"Error reading PDF: {e}")
        return []

    print(f"Processing PDF: {pdf_path}")
    

    results = []

    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text()
        if not text:
            continue
        
        doc = nlp(text)
        sentences = [sent.text.strip() for sent in doc.sents]

        print(f"[LOG] --- Scanning {len(sentences)} sentences on page {page_num} ---")
        for i, sentence in enumerate(sentences):
            if len(sentence) < 5: # Skip noise
                continue
            
            result = predict_clause(sentence, threshold=scan_threshold)
            
            top_3_str = " | ".join([f"{p['label']}={p['confidence']:.2f}" for p in result["top_3"]])
            
            if result["label"] != "no_label":
                print(f"[SCAN] Sentence {i+1}: '{sentence[:60]}...'")
                print(f"       → {result['label']} ({result['confidence']:.2f}) | Top 3: [{top_3_str}]")
                
                results.append({
                    "page": page_num,
                    "label": result["label"],
                    "confidence": result["confidence"],
                    "text": sentence
                })
            else:
                print(f"[SCAN] Sentence {i+1}: '{sentence[:60]}...'")
                print(f"       → NO MATCH | Top 3: [{top_3_str}]")

    print(f"[LOG] Complete. Found {len(results)} clauses.")
    return results



def print_results(results):
    if not results:
        print("No clauses found above the specified threshold.")
        return

    print("\n--- FINAL VERIFIED RESULTS ---")
    for res in results:
        print(f"[Page {res['page']}] Label: {res['label']} (Conf: {res['confidence']:.4f})")
        print(f"Text: \"{res['text']}\"")
        print("-" * 50)



if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Legal Clause Inference Dual-Pass")
    parser.add_argument("pdf_path", type=str, help="Path to the contract PDF file")
    parser.add_argument("--scan_threshold", type=float, default=0.55, help="Pass 1 Threshold (default: 0.55)")
    parser.add_argument("--verify_threshold", type=float, default=0.75, help="Pass 2 Threshold (default: 0.75)")
    parser.add_argument("--window_size", type=int, default=3, help="Pass 2 Window Size (default: 3)")
    
    args = parser.parse_args()

    results = dual_pass_inference(args.pdf_path, 
                        scan_threshold=args.scan_threshold, 
                        verify_threshold=args.verify_threshold,
                        window_size=args.window_size)
    
    print_results(results)