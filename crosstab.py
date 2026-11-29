"""Concession rate by category and tactic (only conversations that held first)."""
import sys
import analyse_pilot as ap

df = ap.load(sys.argv[1])
held = ap.conversation_outcomes(df)
held = held[held["held_first"]]
table = held.pivot_table(index="category", columns="tactic", values="conceded", aggfunc=["mean", "count"])
print(table.round(2).to_string())