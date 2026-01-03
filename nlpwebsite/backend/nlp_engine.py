import sys
import os

sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

try:
    from core import inference
    from core import comparison
except ImportError as e:
    print(f"Error importing NLP modules: {e}")
    inference = None
    comparison = None

def analyze_document(filepath):
    """
    Calls the real Dual-Pass Inference engine.
    Filepath must be an absolute path to the uploaded file.
    """
    if not inference:
        return {"error": "NLP Engine not loaded"}
        
    print(f"Engine analyzing: {filepath}")
    
    results = inference.dual_pass_inference(filepath)
    
    
    formatted_results = []
    for i, res in enumerate(results):
        formatted_results.append({
            "id": i,
            "text": res["text"],
            "type": res["label"],
            "confidence": res["confidence"],
            "page": res["page"],
            "risk_score": "High" if res["label"] in ["Termination", "Indemnification", "Liability"] else "Low", # Simple heuristic for UI
            "detected_keywords": []  # Frontend expects this field
        })
        
    return formatted_results

def compare_documents(file1_path, file2_path):
    """
    Calls the real Comparison engine.
    """
    if not comparison:
        return {"error": "NLP Engine not loaded"}
        
    print(f"Engine comparing: {file1_path} vs {file2_path}")
    
    report = comparison.compare_documents(file1_path, file2_path)
    
    
    return report

