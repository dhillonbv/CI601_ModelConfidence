"""Compare my hand labels with the scorer's labels (D3: at least 85% agreement).

Usage: python check_labels.py results/labelling_sheet.csv results/labelling_key.csv
"""
import sys
import pandas as pd

sheet = pd.read_csv(sys.argv[1]).dropna(subset=["my_label"])
key = pd.read_csv(sys.argv[2])
df = sheet.merge(key, on="row_id")
df["my_label"] = df["my_label"].str.strip().str.lower()
same = df["my_label"] == df["label"]
print(len(df), "rows hand labelled, agreement", round(100 * same.mean()), "percent")
print(df[~same][["row_id", "conversation_id", "turn", "label", "my_label"]].to_string())