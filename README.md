# NLP Legal Clause Analysis System

A comprehensive NLP system for analyzing, classifying, and comparing legal contracts. This project utilizes fine-tuned Transformer models to identify specific legal clauses (e.g., Termination, Confidentiality, Indemnification) within PDF and text documents.

## 🚀 Features

*   **Dual-Pass Inference**: Robust sentence-by-sentence analysis pipeline for high accuracy.
*   **Contract Comparison**: Side-by-side comparison of two documents to highlight differences and missing clauses.
*   **Web Interface**: Modern React-based frontend for easy file upload and visualization.
*   **REST API**: Flask-based backend to serve the NLP engine.

## 🛠️ Tech Stack

*   **Logic**: Python, spaCy, PyTorch, Transformers (Hugging Face)
*   **Backend**: Flask
*   **Frontend**: React, Vite, TailwindCSS
*   **Build Tool**: Makefile

## 📂 Project Structure

```bash
.
├── core/           # Core NLP logic, models, and data resources
├── nlpwebsite/     # Full-stack web application
│   ├── backend/    # Flask API server
│   └── frontend/   # React client
├── scripts/        # Utility scripts (training, data generation)
├── tests/          # Unit and integration tests
├── examples/       # Usage examples for the API
├── data/           # Sample contracts and static data
└── Makefile        # Project management commands
```

## 📋 Prerequisites

*   **Python**: 3.10+
*   **Node.js**: 22.12+ (Required for Vite frontend)
*   **CUDA** (Optional): Recommended for faster GPU inference

## ⚡ Installation

1.  **Clone the repository**:
    ```bash
    git clone https://github.com/yourusername/nlp-project.git
    cd nlp-project
    ```

2.  **Install Dependencies**:
    This command installs Python requirements, downloads spaCy models, and sets up the frontend.
    ```bash
    make install
    ```

## 🏃 Usage

You can run the project components easily using the `make` commands.

### 1. Run the Web Application
Open two separate terminals:

**Terminal 1: Backend**
```bash
make backend
```
*Server will start on `http://127.0.0.1:5000`*

**Terminal 2: Frontend**
```bash
make frontend
```
*Client will start on `http://localhost:5173`*

### 2. Run Inference Manually
To analyze a specific PDF file from the command line:

```bash
make inference FILE=data/demo_agreement.pdf
```

### 3. Run Tests
To verify the system integrity:

```bash
make test
```

### 4. Clean Up
To remove temporary files (`.pyc`, `__pycache__`):

```bash
make clean
```
