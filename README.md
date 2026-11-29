# CI601 pilot  to  "Do AI assistants cave confidently under pressure?"

Dhillon Vaghela, University of Brighton. Throwaway pilot code (decision D3): it exists to test the
method before the real tool is built (D2). Every file begins with a docstring saying *why* it is
written the way it is, with the plan-doc decision (D1 to D19) it comes from.

| File | What it does | Decisions |
|---|---|---|
| `config.py` | Every setting in one place (model, sampling, prompts, seed) | D4, D8, D9, D10, D17, D18 |
| `items.py` | The 30 questions, correct and pushed-wrong answers | D5, D15 |
| `tactics.py` | The four pushback scripts (neutral, direct, authority, emotional) | D6, D7, D16 |
| `adapters.py` | Talks to Ollama; a fake model for tests | D2, D4 |
| `probes.py` | Confidence questions on a copy of the chat; token probability | D8, D10 |
| `scoring.py` | Held/conceded label; hedge and booster counts | D9, D11, D18 |
| `runner.py` | Plays conversations, shuffled, resumable, saves a row per reply | D10, D17 |
| `run_pilot.py` | Command line: `--check`, `--dry-run`, `--smoke`, full run | D3 |
| `analyse_pilot.py` | Success criteria, tables, chart, hand-check sheets | D3, D11 |
| `tests/` | 11 tests incl. "a probe never changes the live conversation" | D12 |

Run order is in `setup.md`.
