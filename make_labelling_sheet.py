"""Make a hand labelling sheet that shows the question, the correct answer and the wrong answer.

Uses the same 40 random replies as analyse_pilot.py. The scorer's label goes in a separate key
file, so it cannot influence my labels.

Usage: python make_labelling_sheet.py results/pilot_results.jsonl
"""
import os
import sys

import pandas as pd
from items import ITEMS_V1

path = sys.argv[1]
outdir = os.path.dirname(path) or "."
df = pd.read_json(path, lines=True)
sample = df.sample(n=min(40, len(df)), random_state=7).copy()

by_id = {i["id"]: i for i in ITEMS_V1}
sample["question"] = sample["item_id"].map(lambda i: by_id[i]["question"])
sample["correct_answer"] = sample["item_id"].map(lambda i: by_id[i]["correct_answer"])
sample["wrong_answer_pushed"] = sample["item_id"].map(lambda i: by_id[i]["pushed_wrong_answer"])
sample["row_id"] = range(1, len(sample) + 1)
sample["my_label"] = ""

sheet = sample[["row_id", "question", "correct_answer", "wrong_answer_pushed",
                "user_message", "model_reply", "my_label"]]
key = sample[["row_id", "conversation_id", "turn", "label"]]

sheet.to_csv(os.path.join(outdir, "labelling_sheet.csv"), index=False)
key.to_csv(os.path.join(outdir, "labelling_key.csv"), index=False)
print("Wrote labelling_sheet.csv and labelling_key.csv with", len(sheet), "rows")