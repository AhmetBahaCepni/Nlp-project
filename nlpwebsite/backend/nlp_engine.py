import sys
import os

# Add parent directory to path to import inference and comparison modules
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..', '..')))

try:
    import inference
    import comparison
except ImportError as e:
    print(f"Error importing NLP modules: {e}")
    # Fallback or dummy if modules are missing (should not happen in this env)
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
    
    # Run inference
    # inference.dual_pass_inference returns [{'page', 'label', 'confidence', 'text'}]
    results = inference.dual_pass_inference(filepath)
    
    # Format for frontend if needed, but the current structure is already good.
    # Frontend expects: type (label), detecting_keywords (optional), risk_score (optional), text
    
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
    
    # Run comparison
    # comparison.compare_documents returns {'summary': ..., 'details': ...}
    report = comparison.compare_documents(file1_path, file2_path)
    
    # Frontend might expect a flat list or the specific dict structure.
    # The user asked for "side-by-side" view matching labels.
    # The 'details' key in the report is exactly that: { 'Label': { 'doc_a': [...], 'doc_b': [...] } }
    
    return report

