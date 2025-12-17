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
    Returns a list of dicts: {'text': ..., 'label': ..., 'confidence': ...}
    """
    print(f"Analyzing {filepath}...")
    full_text = parser.load_document(filepath)
    segments = parser.segment_text(full_text)
    
    analyzed_data = []
    
    for seg in segments:
        # We might want to skip very short segments or numbers
        if len(seg) < 20: 
            # likely noise or header
            continue
            
        pred = inference.predict_clause(seg)
        label = pred["label"]
        confidence = pred["confidence"]
        
        # Keep it if it has a meaningful label OR if we want to show everything.
        # Let's keep everything but flag 'no_label'
        analyzed_data.append({
            "text": seg,
            "label": label,
            "confidence": confidence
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
