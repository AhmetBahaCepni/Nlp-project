import argparse
import ast
import json
import os

import pandas as pd


def detect_clause_columns(df):
    """
    Detect which columns are actual clause text columns.
    We treat as clause columns:
      - all columns that are NOT metadata
      - and do NOT contain 'Answer' in their name
    """
    meta_cols = ["Filename", "Document Name"]
    clause_cols = [
        c for c in df.columns
        if c not in meta_cols and "Answer" not in c
    ]
    return meta_cols, clause_cols


def flatten_clauses(df, meta_cols, clause_cols):
    """
    Turn wide CUAD-style table into a long table:
    one row = one clause span with its label.
    """
    rows = []

    for contract_idx, row in df.iterrows():
        filename = row.get("Filename", None)

        for clause_type in clause_cols:
            cell = row[clause_type]

            # Skip NaNs / empty
            if pd.isna(cell):
                continue
            if isinstance(cell, str) and cell.strip() == "":
                continue

            # Most cells are stringified Python lists: "['...', '...']"
            spans = []
            if isinstance(cell, str):
                try:
                    parsed = ast.literal_eval(cell)
                    # If it's already a list, use it; else wrap in list
                    if isinstance(parsed, list):
                        spans = parsed
                    else:
                        spans = [parsed]
                except Exception:
                    # Fallback: treat whole cell as one span
                    spans = [cell]
            else:
                spans = [str(cell)]

            for span in spans:
                span = str(span).strip()
                # Filter out empty / stray brackets
                if not span or span == "[]":
                    continue

                rows.append(
                    {
                        "filename": filename,
                        "contract_id": contract_idx,
                        "clause_type": clause_type,
                        "clause_text": span,
                    }
                )

    flat_df = pd.DataFrame(rows)
    return flat_df


def build_label_mapping(flat_df):
    """
    Build a label2id mapping sorted alphabetically by clause_type.
    """
    labels = sorted(flat_df["clause_type"].unique())
    label2id = {label: i for i, label in enumerate(labels)}
    return label2id


def main():

    parser = argparse.ArgumentParser(
        description="Preprocess master_clauses.csv into flat clause-level dataset."
    )
    
    parser.add_argument(
        "--input",
        type=str,
        required=True,
        help="Path to master_clauses.csv",
    )
    parser.add_argument(
        "--output_csv",
        type=str,
        default="clauses_flat.csv",
        help="Where to write the flattened CSV",
    )
    parser.add_argument(
        "--labels_json",
        type=str,
        default="label2id.json",
        help="Where to write label2id mapping (JSON)",
    )

    args = parser.parse_args()

    print(f"[+] Loading: {args.input}")
    df = pd.read_csv(args.input)
    print(f"[+] Original shape: {df.shape[0]} rows, {df.shape[1]} columns")

    meta_cols, clause_cols = detect_clause_columns(df)
    print(f"[+] Detected {len(clause_cols)} clause columns:")
    for c in clause_cols:
        print("   -", c)

    flat_df = flatten_clauses(df, meta_cols, clause_cols)
    print(f"[+] Flattened dataset shape: {flat_df.shape[0]} rows, {flat_df.shape[1]} columns")

    # Save flattened CSV
    flat_df.to_csv(args.output_csv, index=False, encoding="utf-8")
    print(f"[+] Saved flattened clauses to: {args.output_csv}")

    # Build and save label mapping
    label2id = build_label_mapping(flat_df)
    with open(args.labels_json, "w", encoding="utf-8") as f:
        json.dump(label2id, f, indent=2, ensure_ascii=False)
    print(f"[+] Saved label2id mapping to: {args.labels_json}")
    print("[+] label2id:")
    for label, idx in label2id.items():
        print(f"   {idx:2d}: {label}")


if __name__ == "__main__":
    main()