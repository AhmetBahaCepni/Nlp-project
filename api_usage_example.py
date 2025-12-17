"""
Example usage of the NLP modules for the Backend.
"""
import parser
import comparison

def example_analysis():
    # 1. Parse a document
    file_path = "contract_a.txt"
    print(f"Loading {file_path}...")
    text = parser.load_document(file_path)
    
    # 2. Segment
    segments = parser.segment_text(text)
    print(f"Found {len(segments)} segments.")
    
    # 3. Analyze (this uses the ML model)
    # Note: Requires configured PyTorch environment
    try:
        results = comparison.analyze_document(file_path)
        for res in results:
            print(f"Segment: {res['text'][:30]}... -> Label: {res['label']} ({res['confidence']:.2f})")
    except ImportError as e:
        print(f"ML Model could not run due to missing dependencies: {e}")
        
def example_comparison():
    # Compare two contracts
    try:
        report = comparison.compare_documents("contract_a.txt", "contract_b.txt")
        print("Comparison Summary:", report["summary"])
    except Exception as e:
        print(f"Comparison failed: {e}")

if __name__ == "__main__":
    example_analysis()
    example_comparison()
