import os
import json
import argparse
from warnings import filterwarnings

# Suppress warnings
filterwarnings("ignore")

import parser
import inference

def analyze_document(filepath):
    """
    Parses a document and predicts labels for each segment.
    Uses dual-pass inference for PDFs for better accuracy.
    Returns a list of dicts: {'text': ..., 'label': ..., 'confidence': ...}
    """
    ext = os.path.splitext(filepath)[1].lower()
    
    if ext == ".pdf":
        print(f"Analyzing PDF {filepath} with Dual-Pass Inference...")
        # Use our robust dual-pass logic
        results = inference.dual_pass_inference(filepath)
        # Standardize keys
        # inference returns: {'page':..., 'label':..., 'confidence':..., 'text':...}
        standardized = []
        for r in results:
            standardized.append({
                "text": r["text"],
                "label": r["label"],
                "confidence": r["confidence"],
                "page": r["page"]
            })
        return standardized
        
    else:
        # Fallback for TXT/DOCX
        print(f"Analyzing {filepath} (Legacy Mode)...")
        full_text = parser.load_document(filepath)
        segments = parser.segment_text(full_text)
        
        analyzed_data = []
        
        for seg in segments:
            if len(seg) < 20: 
                continue
                
            pred = inference.predict_clause(seg)
            analyzed_data.append({
                "text": seg,
                "label": pred["label"],
                "confidence": pred["confidence"]
            })
            
        return analyzed_data

def compare_documents(file_a, file_b):
    """
    Compares two documents based on their analyzed clauses.
    """
    data_a = analyze_document(file_a)
    data_b = analyze_document(file_b)
    
    # Organize by label
    # { 'Termination': [text1, text2], ... }
    clauses_a = {}
    clauses_b = {}
    
    for item in data_a:
        lbl = item['label']
        if lbl not in clauses_a: clauses_a[lbl] = []
        clauses_a[lbl].append(item['text'])
        
    for item in data_b:
        lbl = item['label']
        if lbl not in clauses_b: clauses_b[lbl] = []
        clauses_b[lbl].append(item['text'])
        
    # Find intersection and diffs of LABELS
    labels_a = set(clauses_a.keys())
    labels_b = set(clauses_b.keys())
    
    common_labels = labels_a.intersection(labels_b)
    unique_a = labels_a - labels_b
    unique_b = labels_b - labels_a
    
    report = {
        "summary": {
            "total_clauses_a": len(data_a),
            "total_clauses_b": len(data_b),
            "unique_labels_a": list(unique_a),
            "unique_labels_b": list(unique_b),
            "common_labels": list(common_labels)
        },
        "details": {}
    }
    
    # Detailed comparison for common labels
    # We can just list texts side by side.
    # Since there might be multiple clauses of same type, we just list them all.
    for lbl in common_labels:
        report["details"][lbl] = {
            "doc_a": clauses_a[lbl],
            "doc_b": clauses_b[lbl]
        }
    
    # Add unique labels to details so frontend can access them
    for lbl in unique_a:
        report["details"][lbl] = {
            "doc_a": clauses_a[lbl],
            "doc_b": []
        }
    
    for lbl in unique_b:
        report["details"][lbl] = {
            "doc_a": [],
            "doc_b": clauses_b[lbl]
        }
        
    return report

def main():
    argparser = argparse.ArgumentParser(description="Compare two contracts.")
    argparser.add_argument("file_a", help="Path to first contract")
    argparser.add_argument("file_b", help="Path to second contract")
    argparser.add_argument("--output", default="comparison_report.json", help="Output JSON file")
    
    args = argparser.parse_args()
    
    if not os.path.exists(args.file_a) or not os.path.exists(args.file_b):
        print("Error: One or both files do not exist.")
        return

    report = compare_documents(args.file_a, args.file_b)
    
    print("\n--- COMPARISON REPORT ---")
    print(f"Unique to Doc A: {report['summary']['unique_labels_a']}")
    print(f"Unique to Doc B: {report['summary']['unique_labels_b']}")
    print(f"Common Labels: {len(report['summary']['common_labels'])}")
    
    with open(args.output, "w", encoding="utf-8") as f:
        json.dump(report, f, indent=2, ensure_ascii=False)
    print(f"\nFull report saved to {args.output}")

if __name__ == "__main__":
    main()
