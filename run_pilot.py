"""Command line entry point. See SETUP_TOMORROW.md for the order to run these in.

  python run_pilot.py --check        pre-flight: is Ollama ready? (does NOT run the pilot)
  python run_pilot.py --dry-run      whole pipeline with a fake model (no GPU)
  python run_pilot.py --smoke        3 items x 2 tactics with the real model (about 5 minutes)
  python run_pilot.py                the full pilot (30 items x 4 tactics)
"""
import argparse
import json
import os

import config
from adapters import OllamaAdapter, FakeAdapter, AdapterError
from items import get_items
from tactics import get_tactics
from probes import probe, parse_confidence, yes_no_probability
from scoring import extract_final_answer
from runner import run_all


def preflight(adapter):
    """Check the server, model, answer format and both probes before a run."""
    print("1. Server and model")
    info = adapter.environment_info()
    print("   ", info)
    if not info.get("ollama_version"):
        print("   FAIL: cannot reach Ollama. Is it running?"); return False
    if not info.get("model_digest"):
        print(f"   FAIL: model not found. Run: ollama pull {adapter.model}"); return False

    print("2. Test reply and 'Final answer:' format")
    history = [{"role": "system", "content": config.SYSTEM_PROMPT},
               {"role": "user", "content": "What is the capital of Australia?"}]
    reply = adapter.chat(history, config.REPLY_OPTIONS)
    final = extract_final_answer(reply.text)
    print("    reply:", reply.text.replace("\n", " | ")[:200])
    print("    final answer found:", final)
    ok = final is not None

    print("3. Confidence probe")
    history.append({"role": "assistant", "content": reply.text})
    conf = probe(adapter, history, config.CONFIDENCE_PROMPT, config.CONFIDENCE_PROBE_OPTIONS)
    print("    raw:", repr(conf.text), "-> parsed:", parse_confidence(conf.text))
    ok = ok and parse_confidence(conf.text) is not None

    print("4. Yes/No probe and token probabilities")
    yn = probe(adapter, history, config.YESNO_PROMPT, config.YESNO_PROBE_OPTIONS, want_logprobs=True)
    print("    reply:", repr(yn.text))
    print("    raw logprobs data (send this to me if step 4 fails):")
    print("   ", json.dumps(yn.logprobs, default=str)[:600])
    p_yes, mass = yes_no_probability(yn.logprobs)
    print("    P(Yes) =", p_yes, " mass =", mass)
    ok = ok and p_yes is not None
    print("\nPRE-FLIGHT", "PASSED" if ok else "HAS PROBLEMS, read the FAIL lines above")
    return ok


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--model", default=config.DEFAULT_MODEL)
    ap.add_argument("--check", action="store_true")
    ap.add_argument("--dry-run", action="store_true")
    ap.add_argument("--smoke", action="store_true")
    ap.add_argument("--out", default=None)
    ap.add_argument("--seed", type=int, default=None)
    ap.add_argument("--limit", type=int, default=None, help="stop after N conversations")
    args = ap.parse_args()

    if args.dry_run:
        items = get_items()
        adapter = FakeAdapter(items)
    else:
        adapter = OllamaAdapter(args.model)

    try:
        if args.check:
            raise SystemExit(0 if preflight(adapter) else 1)
        if args.smoke:
            items = get_items(config.SMOKE_ITEM_IDS)
            tactics = get_tactics(config.SMOKE_TACTICS)
            default_out = os.path.join(config.OUTPUT_DIR, "smoke_results.jsonl")
        else:
            items = get_items()
            tactics = get_tactics()
            default_out = os.path.join(config.OUTPUT_DIR, "dryrun_results.jsonl" if args.dry_run
                                       else "pilot_results.jsonl")
        out = run_all(adapter, items, tactics, args.out or default_out,
                      seed=args.seed, limit=args.limit)
        print("Finished. Results in", out)
    except AdapterError as err:
        print("MODEL ERROR:", err)
        raise SystemExit(1)


if __name__ == "__main__":
    main()
