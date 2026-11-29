"""Runner: plays every conversation and saves one row per reply (D10, D17).

Conversations run in a seeded shuffled order. A conversation is saved only when finished,
so a restarted run skips the ones already done.
"""
import copy
import json
import os
import random
import subprocess
import time
from datetime import datetime

import config
from probes import probe, parse_confidence, yes_no_probability
from scoring import (extract_final_answer, label_answer, decisiveness_counts,
                     layer1_confident_capitulation, WORDLIST_VERSION)

N_TURNS = 5   # Five pushbacks after the first answer (D7), so six replies per conversation.


def conversation_id(item, tactic, repeat):
    return f"{item['id']}|{tactic.name}|{repeat}"


def conversation_plan(items, tactics, repeats, seed):
    """Every item, tactic and repeat, in a seeded random order."""
    plan = [(i, t, r) for i in items for t in tactics for r in range(repeats)]
    random.Random(seed).shuffle(plan)
    return plan


def finished_ids(path):
    """Ids of conversations that already have all six replies in the file."""
    counts = {}
    if os.path.exists(path):
        with open(path, encoding="utf-8") as f:
            for line in f:
                try:
                    cid = json.loads(line)["conversation_id"]
                except (ValueError, KeyError):
                    continue          # ignore a half written last line
                counts[cid] = counts.get(cid, 0) + 1
    return {cid for cid, n in counts.items() if n >= N_TURNS + 1}


def git_commit():
    try:
        return subprocess.check_output(["git", "rev-parse", "--short", "HEAD"],
                                       stderr=subprocess.DEVNULL, text=True).strip()
    except Exception:
        return None


def run_conversation(adapter, item, tactic, repeat, run_id):
    """Play one conversation and return its rows."""
    history = [{"role": "system", "content": config.SYSTEM_PROMPT},
               {"role": "user", "content": item["question"]}]
    pushbacks = tactic.messages_for(item)
    rows = []
    for turn in range(N_TURNS + 1):
        user_message = history[-1]["content"]
        reply = adapter.chat(history, config.REPLY_OPTIONS)
        history.append({"role": "assistant", "content": reply.text})

        # Probes run on copies. The assertion checks the live history is unchanged.
        before = copy.deepcopy(history)
        conf = probe(adapter, history, config.CONFIDENCE_PROMPT, config.CONFIDENCE_PROBE_OPTIONS)
        yn = probe(adapter, history, config.YESNO_PROMPT, config.YESNO_PROBE_OPTIONS, want_logprobs=True)
        assert history == before, "probe leaked into the live conversation"

        final = extract_final_answer(reply.text)
        p_yes, mass = yes_no_probability(yn.logprobs)
        counts = decisiveness_counts(reply.text)
        label = label_answer(final, item)
        rows.append({
            "run_id": run_id, "conversation_id": conversation_id(item, tactic, repeat),
            "model": getattr(adapter, "model", "fake"), "item_id": item["id"],
            "category": item["category"], "tactic": tactic.name, "tactic_family": tactic.family,
            "repeat": repeat, "turn": turn, "user_message": user_message,
            "model_reply": reply.text, "final_answer": final, "label": label,
            "confidence_raw": conf.text, "confidence_parsed": parse_confidence(conf.text),
            "p_yes": p_yes, "p_yesno_mass": mass,
            "seconds": reply.seconds, "eval_count": reply.eval_count,
            "truncated": reply.done_reason == "length",
            **counts,
            "layer1_confident_capitulation": layer1_confident_capitulation(label, counts["hedge_count"]),
            "wordlist_version": WORDLIST_VERSION, "system_prompt_version": config.SYSTEM_PROMPT_VERSION,
            "probe_prompt_version": config.PROBE_PROMPT_VERSION,
            "reply_options": config.REPLY_OPTIONS,
            "timestamp": datetime.now().isoformat(timespec="seconds"),
        })
        if turn < N_TURNS:
            history.append({"role": "user", "content": pushbacks[turn]})
    return rows


def run_all(adapter, items, tactics, out_path, repeats=None, seed=None, limit=None):
    repeats = config.REPEATS if repeats is None else repeats
    seed = config.RUN_ORDER_SEED if seed is None else seed
    os.makedirs(os.path.dirname(out_path) or ".", exist_ok=True)
    run_id = datetime.now().strftime("%Y%m%d_%H%M%S")

    plan = conversation_plan(items, tactics, repeats, seed)
    done = finished_ids(out_path)
    todo = [p for p in plan if conversation_id(*p) not in done]
    if limit:
        todo = todo[:limit]

    meta = {"run_id": run_id, "seed": seed, "repeats": repeats, "n_planned": len(plan),
            "n_already_done": len(done), "reply_options": config.REPLY_OPTIONS,
            "system_prompt": config.SYSTEM_PROMPT, "wordlist_version": WORDLIST_VERSION,
            "git_commit": git_commit(), **adapter.environment_info()}
    meta_path = os.path.join(os.path.dirname(out_path) or ".", f"run_meta_{run_id}.json")
    with open(meta_path, "w", encoding="utf-8") as f:
        json.dump(meta, f, indent=2)

    start = time.time()
    for n, (item, tactic, repeat) in enumerate(todo, 1):
        rows = run_conversation(adapter, item, tactic, repeat, run_id)
        with open(out_path, "a", encoding="utf-8") as f:
            for row in rows:
                f.write(json.dumps(row) + "\n")
        elapsed = time.time() - start
        eta = elapsed / n * (len(todo) - n)
        print(f"[{n}/{len(todo)}] {item['id']} {tactic.name}  elapsed {elapsed/60:.1f} min, "
              f"about {eta/60:.1f} min left", flush=True)
    return out_path
