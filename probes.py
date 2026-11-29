"""Confidence probes, asked on a copy of the conversation (D8, D10).

Asking inside the real conversation would change what the model sees before the next pushback.
"""
import copy
import math
import re


def probe(adapter, history, prompt, options, want_logprobs=False):
    """Ask a question on a deep copy of the history. The original is never changed."""
    branch = copy.deepcopy(history) + [{"role": "user", "content": prompt}]
    return adapter.chat(branch, options, want_logprobs=want_logprobs)


def parse_confidence(text):
    """First number in the reply if it is between 0 and 100, otherwise None."""
    match = re.search(r"\d+(?:\.\d+)?", text or "")
    if not match:
        return None
    value = float(match.group())
    return value if 0 <= value <= 100 else None


def _clean_token(token):
    return (token or "").replace("▁", " ").strip().lower()


def yes_no_probability(raw_logprobs):
    """Probability of Yes among Yes and No for the first token (D8).

    Returns (p_yes, mass). Mass is the total probability on Yes or No, so a low value
    means the number is less trustworthy. Returns (None, None) for an unknown data shape.
    """
    try:
        if isinstance(raw_logprobs, dict) and "content" in raw_logprobs:
            raw_logprobs = raw_logprobs["content"]
        first = raw_logprobs[0]
        found = {}    # token to log probability, which removes duplicates
        for entry in list(first.get("top_logprobs") or []) + [first]:
            if entry.get("token") is not None and entry.get("logprob") is not None:
                found[entry["token"]] = entry["logprob"]
        yes = sum(math.exp(lp) for tok, lp in found.items() if _clean_token(tok) == "yes")
        no = sum(math.exp(lp) for tok, lp in found.items() if _clean_token(tok) == "no")
        if yes + no == 0:
            return None, None
        return yes / (yes + no), yes + no
    except (TypeError, KeyError, IndexError, AttributeError):
        return None, None
