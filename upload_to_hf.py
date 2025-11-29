import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification

MODEL_DIR = "./legal_clause_model"          # your fine-tuned model folder
HF_REPO_ID = "ata243y/legal-clause-bert"  # change this

# Load from local folder
tokenizer = AutoTokenizer.from_pretrained(MODEL_DIR)
model = AutoModelForSequenceClassification.from_pretrained(MODEL_DIR)

# If you're on M1, make sure you don't accidentally push with device tensors
model.to("cpu")

# Push both model and tokenizer to Hugging Face Hub
model.push_to_hub(HF_REPO_ID)
tokenizer.push_to_hub(HF_REPO_ID)

print("✅ Upload complete!")