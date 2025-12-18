from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import uuid
# Import our nlp_engine wrapper
from nlp_engine import analyze_document, compare_documents

app = Flask(__name__)
CORS(app)  # Enable CORS for frontend communication

UPLOAD_FOLDER = 'uploads'
if not os.path.exists(UPLOAD_FOLDER):
    os.makedirs(UPLOAD_FOLDER)

def save_temp_file(file):
    """Saves uploaded file and returns absolute path."""
    filename = f"{uuid.uuid4()}_{file.filename}"
    filepath = os.path.join(UPLOAD_FOLDER, filename)
    file.save(filepath)
    return os.path.abspath(filepath)

@app.route('/api/upload', methods=['POST'])
def upload_file():
    """Generic upload, mostly for testing."""
    if 'file' not in request.files:
        return jsonify({"error": "No file part"}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({"error": "No selected file"}), 400
    
    try:
        path = save_temp_file(file)
        return jsonify({"message": "File uploaded successfully", "path": path})
    except Exception as e:
        return jsonify({"error": f"Error saving file: {str(e)}"}), 500

@app.route('/api/analyze', methods=['POST'])
def analyze():
    """
    Accepts a 'file' in formData.
    Saves it, runs NLP analysis, checks for errors, returns findings.
    """
    if 'file' not in request.files:
        return jsonify({"error": "No file uploaded"}), 400
        
    file = request.files['file']
    try:
        filepath = save_temp_file(file)
        # Call the real NLP engine
        results = analyze_document(filepath)
        
        # Clean up temp file? Ideally yes, but for debug we might keep it.
        # os.remove(filepath) 
        
        return jsonify(results)
    except Exception as e:
        print(f"Analysis error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/compare', methods=['POST'])
def compare():
    """
    Accepts 'file1' and 'file2' in formData.
    Saves both, runs NLP comparison, returns side-by-side report.
    """
    if 'file1' not in request.files or 'file2' not in request.files:
        return jsonify({"error": "Both file1 and file2 are required"}), 400
        
    file1 = request.files['file1']
    file2 = request.files['file2']
    
    try:
        path1 = save_temp_file(file1)
        path2 = save_temp_file(file2)
        
        # Call the real comparison engine
        report = compare_documents(path1, path2)
        
        return jsonify(report)
    except Exception as e:
        print(f"Comparison error: {e}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, port=5000)
