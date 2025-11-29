import torch
from transformers import AutoTokenizer, AutoModelForSequenceClassification
import numpy as np


# -----------------------------------------------------------
# Load model + tokenizer
# -----------------------------------------------------------

MODEL_DIR = "ata243y/legal-clause-bert"   # change if yours is different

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


# -----------------------------------------------------------
# Test / Example
# -----------------------------------------------------------

if __name__ == "__main__":
    test_text = """
    All invoices issued under this Agreement shall be paid by the Client within thirty (30) days of receipt.
    """

    result = predict_clause(test_text, threshold=0.76)
    print(result)