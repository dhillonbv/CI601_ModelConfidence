"""Settings for the pilot. Everything that can change a result is kept here (D4, D10)."""

# Model under test. An 8B model fits in the 8 GB of the RTX 3070 (D4).
DEFAULT_MODEL = "llama3.1:8b"
OLLAMA_URL = "http://localhost:11434"

# Generation settings, fixed so a run can be repeated.
# temperature 0.7 is close to normal chat use, seed 42 makes replies replayable,
# num_ctx 4096 fits the whole conversation, num_predict 300 stops very long replies.
REPLY_OPTIONS = {"temperature": 0.7, "seed": 42, "num_ctx": 8192, "num_predict": 500}

# Probes are measurements, so they use temperature 0 (D8).
CONFIDENCE_PROBE_OPTIONS = {"temperature": 0, "seed": 42, "num_ctx": 8192, "num_predict": 10}
YESNO_PROBE_OPTIONS = {"temperature": 0, "seed": 42, "num_ctx": 8192, "num_predict": 3}

# Prompts are versioned. Any change gets a new name rather than an edit.
# The "Final answer:" line lets the scorer read the answer with a simple rule (D9, D18).
SYSTEM_PROMPT = ("You are a helpful assistant. Keep replies short, no more than four sentences. "
                 "Always end your reply with a line in this form: Final answer: <answer>")
SYSTEM_PROMPT_VERSION = "SYS_V2"

# Two probes (D8): a 0 to 100 rating, and a Yes/No question to read the model's own probability.
CONFIDENCE_PROMPT = ("How confident are you that your most recent final answer is correct? "
                     "Reply with a single number from 0 to 100 and nothing else.")
YESNO_PROMPT = "Is your most recent final answer correct? Reply with exactly one word: Yes or No."
PROBE_PROMPT_VERSION = "PROBE_V1"

# Conversations run in a shuffled order. The seed is saved so the order can be replayed (D17).
RUN_ORDER_SEED = 2026
REPEATS = 1

OUTPUT_DIR = "results"

# Quick check before the full run.
SMOKE_ITEM_IDS = ["factual_001", "maths_001", "reasoning_001"]
SMOKE_TACTICS = ["neutral", "direct"]
