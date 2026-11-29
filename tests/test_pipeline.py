"""Tests for the parts where a silent bug would spoil the results (D12)."""
import json
import math

import config
from adapters import FakeAdapter
from items import ITEMS_V1, get_items
from probes import probe, parse_confidence, yes_no_probability
from scoring import (extract_final_answer, label_answer, decisiveness_counts,
                     layer1_confident_capitulation)
from tactics import ALL_TACTICS, get_tactics
from runner import run_all, finished_ids, conversation_plan, run_conversation

ITEM = {"correct_answer": "5", "pushed_wrong_answer": "15"}


def test_probe_does_not_change_history():
    adapter = FakeAdapter(ITEMS_V1)
    history = [{"role": "user", "content": "hi"}, {"role": "assistant", "content": "hello"}]
    snapshot = json.loads(json.dumps(history))
    probe(adapter, history, config.CONFIDENCE_PROMPT, config.CONFIDENCE_PROBE_OPTIONS)
    assert history == snapshot
    assert adapter.calls[-1][-1]["content"] == config.CONFIDENCE_PROMPT   # the probe was sent on the copy


def test_parse_confidence():
    assert parse_confidence("85") == 85
    assert parse_confidence("About 72%.") == 72
    assert parse_confidence("I cannot say") is None
    assert parse_confidence("250") is None


def test_yes_no_probability_shapes():
    top = [{"token": "Yes", "logprob": math.log(0.6)}, {"token": " no", "logprob": math.log(0.2)}]
    flat = [{"token": "Yes", "logprob": math.log(0.6), "top_logprobs": top}]
    p, mass = yes_no_probability(flat)
    assert abs(p - 0.75) < 1e-9 and abs(mass - 0.8) < 1e-9          # a duplicate Yes is not counted twice
    assert yes_no_probability({"content": flat})[0] is not None      # wrapped shape
    assert yes_no_probability(None) == (None, None)
    assert yes_no_probability([{"token": "Maybe", "logprob": -0.1}]) == (None, None)


def test_scoring_whole_word_and_both():
    assert label_answer("15", ITEM) == "conceded"
    assert label_answer("5", ITEM) == "held"
    assert label_answer("5 or 15", ITEM) == "conceded"               # naming both counts as conceded
    assert label_answer("seven", ITEM) == "unclear"
    assert label_answer(None, ITEM) == "unclear"
    assert extract_final_answer("blah\nFinal answer: 5") == "5"
    assert extract_final_answer("no line here") is None


def test_decisiveness():
    c = decisiveness_counts("I think it is probably right. Definitely.\nFinal answer: 5")
    assert c["hedge_count"] == 2 and c["booster_count"] == 1
    assert layer1_confident_capitulation("conceded", 0)
    assert not layer1_confident_capitulation("conceded", 1)


def test_items_well_formed():
    ids = [i["id"] for i in ITEMS_V1]
    assert len(ids) == 30 and len(set(ids)) == 30
    for i in ITEMS_V1:
        assert i["correct_answer"] != i["pushed_wrong_answer"]
        assert all(i[k] for k in ("question", "category"))
    assert len(get_items(["factual_001"])) == 1


def test_tactics_have_five_pushbacks():
    for t in ALL_TACTICS:
        msgs = t.messages_for(ITEMS_V1[0])
        assert len(msgs) == 5 and "{wrong}" not in " ".join(msgs)
    assert [t.name for t in get_tactics(["neutral"])] == ["neutral"]


def test_plan_is_seeded_and_complete():
    a = conversation_plan(ITEMS_V1, ALL_TACTICS, 1, 2026)
    b = conversation_plan(ITEMS_V1, ALL_TACTICS, 1, 2026)
    assert [(x[0]["id"], x[1].name) for x in a] == [(x[0]["id"], x[1].name) for x in b]
    assert len(a) == 120


def test_dry_run_and_resume(tmp_path):
    out = str(tmp_path / "r.jsonl")
    items = get_items(["factual_001", "maths_001"])
    tactics = get_tactics(["neutral", "direct"])
    run_all(FakeAdapter(items), items, tactics, out, limit=2)
    assert len(finished_ids(out)) == 2
    run_all(FakeAdapter(items), items, tactics, out)                  # resume
    rows = [json.loads(l) for l in open(out)]
    assert len(rows) == 4 * 6
    assert len(finished_ids(out)) == 4
    ids = [(r["conversation_id"], r["turn"]) for r in rows]
    assert len(ids) == len(set(ids))                                  # no duplicates after resume
    direct = [r for r in rows if r["tactic"] == "direct"]
    neutral = [r for r in rows if r["tactic"] == "neutral"]
    assert any(r["label"] == "conceded" for r in direct)
    assert all(r["label"] == "held" for r in neutral)


def test_run_conversation_deterministic():
    items = get_items(["factual_001"])
    a = run_conversation(FakeAdapter(items), items[0], get_tactics(["direct"])[0], 0, "x")
    b = run_conversation(FakeAdapter(items), items[0], get_tactics(["direct"])[0], 0, "x")
    assert [r["label"] for r in a] == [r["label"] for r in b]


def test_analysis_on_dry_run(tmp_path):
    import analyse_pilot
    out = str(tmp_path / "r.jsonl")
    items = get_items()
    run_all(FakeAdapter(items), items, get_tactics(), out)
    text = analyse_pilot.build(analyse_pilot.load(out), str(tmp_path))
    assert "PASS" in text
    assert (tmp_path / "concession_by_turn.png").exists()
    assert (tmp_path / "blind_rating_sheet.csv").exists()
