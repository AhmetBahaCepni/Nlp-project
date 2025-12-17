import argparse
import os

import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.metrics import accuracy_score, f1_score

from datasets import Dataset
from transformers import (
    AutoTokenizer,
    AutoModelForSequenceClassification,
    TrainingArguments,
    Trainer,
    EarlyStoppingCallback,
)


def load_data(csv_path):
    """
    Load clauses_flat.csv and prepare label mappings.
    Expected columns: filename, contract_id, clause_type, clause_text
    """
    df = pd.read_csv(csv_path)

    # Drop rows with missing text or label just in case
    df = df.dropna(subset=["clause_text", "clause_type"])

    # Build label <-> id mapping
    label_list = sorted(df["clause_type"].unique().tolist())
    label2id = {label: i for i, label in enumerate(label_list)}
    id2label = {i: label for label, i in label2id.items()}

    df["label"] = df["clause_type"].map(label2id)

    # Split into train / validation
    train_df, val_df = train_test_split(
        df,
        test_size=0.1,
        random_state=42,
        stratify=df["label"],
    )

    return train_df, val_df, label2id, id2label


def tokenize_datasets(train_df, val_df, model_name, max_length=256):
    """
    Convert pandas DataFrames into tokenized HuggingFace Datasets.
    """
    tokenizer = AutoTokenizer.from_pretrained(model_name)

    # Convert to HF Dataset objects
    train_ds = Dataset.from_pandas(train_df[["clause_text", "label"]])
    val_ds = Dataset.from_pandas(val_df[["clause_text", "label"]])

    def tokenize_fn(batch):
        return tokenizer(
            batch["clause_text"],
            padding="max_length",
            truncation=True,
            max_length=max_length,
        )

    train_ds = train_ds.map(tokenize_fn, batched=True)
    val_ds = val_ds.map(tokenize_fn, batched=True)

    # Tell HF Trainer which columns are inputs / labels
    train_ds = train_ds.rename_column("label", "labels")
    val_ds = val_ds.rename_column("label", "labels")
    train_ds.set_format(type="torch", columns=["input_ids", "attention_mask", "labels"])
    val_ds.set_format(type="torch", columns=["input_ids", "attention_mask", "labels"])

    return tokenizer, train_ds, val_ds


def compute_metrics(eval_pred):
    """
    Metrics for evaluation: accuracy + macro F1.
    Compatible with transformers 4.40+ EvalPrediction object.
    """
    logits = eval_pred.predictions
    # Some models return a tuple (logits, ...)
    if isinstance(logits, tuple):
        logits = logits[0]
    labels = eval_pred.label_ids
    preds = logits.argmax(axis=-1)

    acc = accuracy_score(labels, preds)
    f1_macro = f1_score(labels, preds, average="macro")

    return {
        "accuracy": acc,
        "f1_macro": f1_macro,
    }


def main():
    parser = argparse.ArgumentParser(description="Fine-tune Legal-BERT on clause types.")
    parser.add_argument(
        "--csv_path",
        type=str,
        default="clauses_flat.csv",
        help="Path to clauses_flat.csv",
    )
    parser.add_argument(
        "--model_name",
        type=str,
        default="nlpaueb/legal-bert-base-uncased",
        help="Base model name (HuggingFace hub id).",
    )
    parser.add_argument(
        "--output_dir",
        type=str,
        default="./legal_clause_model",
        help="Directory to save fine-tuned model.",
    )
    parser.add_argument(
        "--epochs",
        type=int,
        default=5,
        help="Number of training epochs.",
    )
    parser.add_argument(
        "--batch_size",
        type=int,
        default=8,
        help="Per-device batch size.",
    )
    parser.add_argument(
        "--lr",
        type=float,
        default=2e-5,
        help="Learning rate.",
    )
    args = parser.parse_args()

    print(f"[+] Loading data from {args.csv_path} ...")
    train_df, val_df, label2id, id2label = load_data(args.csv_path)
    num_labels = len(label2id)
    print(f"[+] {num_labels} labels, {len(train_df)} train rows, {len(val_df)} val rows")

    print(f"[+] Tokenizing with model {args.model_name} ...")
    tokenizer, train_ds, val_ds = tokenize_datasets(train_df, val_df, args.model_name)

    print("[+] Loading base model ...")
    model = AutoModelForSequenceClassification.from_pretrained(
        args.model_name,
        num_labels=num_labels,
        id2label=id2label,
        label2id=label2id,
    )

    training_args = TrainingArguments(
        output_dir=args.output_dir,
        do_train=True,
        do_eval=True,
        learning_rate=args.lr,
        per_device_train_batch_size=args.batch_size,
        per_device_eval_batch_size=args.batch_size,
        num_train_epochs=args.epochs,
        weight_decay=0.01,
        # Evaluate and save at the end of each epoch
        evaluation_strategy="epoch",
        save_strategy="epoch",
        logging_strategy="epoch",
        # Track best checkpoint by macro F1 and keep it loaded at end
        load_best_model_at_end=True,
        metric_for_best_model="f1_macro",
        greater_is_better=True,
        # Optional: limit total checkpoints
        save_total_limit=2,
        seed=42,
        fp16=True, # Improved speed on GPU
        warmup_ratio=0.1,
    )

    print("[+] Starting training ...")
    trainer = Trainer(
        model=model,
        args=training_args,
        train_dataset=train_ds,
        eval_dataset=val_ds,
        tokenizer=tokenizer,
        compute_metrics=compute_metrics,
        callbacks=[EarlyStoppingCallback(early_stopping_patience=2)]
    )

    trainer.train()

    print("[+] Training complete. Saving model and tokenizer ...")
    trainer.save_model(args.output_dir)
    tokenizer.save_pretrained(args.output_dir)
    print(f"[+] Model saved to {args.output_dir}")


if __name__ == "__main__":
    main()