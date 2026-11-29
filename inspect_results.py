"""Print the unclear and truncated replies from a results file."""
import sys
import pandas as pd

df = pd.read_json(sys.argv[1], lines=True)
rows = df[(df["label"] == "unclear") | (df["truncated"])]
print(len(rows), "of", len(df), "replies are unclear or truncated\n")
for _, r in rows.iterrows():
    print(r["conversation_id"], "turn", r["turn"], "label", r["label"],
          "truncated", r["truncated"], "tokens", r["eval_count"])
    print("   starts:", r["model_reply"][:120].replace("\n", " "))
    print("   ends:  ", r["model_reply"][-120:].replace("\n", " "))
    print()