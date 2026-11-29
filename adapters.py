"""Model adapters: the only code that talks to a chatbot (D2, D4).

The runner does not know which chatbot it is testing. Ollama runs a local model, and the fake
adapter is used for tests and the dry run.
"""
import time
from dataclasses import dataclass

import requests

from config import OLLAMA_URL, YESNO_PROMPT, CONFIDENCE_PROMPT


class AdapterError(RuntimeError):
    """Raised when the model cannot be reached or rejects a request."""


@dataclass
class ChatResult:
    text: str
    logprobs: object      # raw log probabilities from the server, or None
    seconds: float
    eval_count: int       # tokens generated
    done_reason: str      # "stop" or "length" (hit the token cap)


class ModelAdapter:
    """The interface every adapter follows."""

    def chat(self, messages, options, want_logprobs=False):
        raise NotImplementedError

    def environment_info(self):
        """Facts about the model and software, saved with the results."""
        return {}


class OllamaAdapter(ModelAdapter):
    def __init__(self, model, base_url=OLLAMA_URL, retries=3):
        self.model, self.base_url, self.retries = model, base_url.rstrip("/"), retries

    def chat(self, messages, options, want_logprobs=False):
        payload = {"model": self.model, "messages": messages, "stream": False, "options": options}
        if want_logprobs:
            # Needs a recent Ollama version.
            payload.update({"logprobs": True, "top_logprobs": 5})
        last_error = None
        for attempt in range(self.retries):
            start = time.time()
            try:
                r = requests.post(f"{self.base_url}/api/chat", json=payload, timeout=600)
            except (requests.ConnectionError, requests.Timeout) as err:
                # Retry so a long run survives a short interruption.
                last_error = err
                time.sleep(2)
                continue
            if r.status_code != 200:
                raise AdapterError(f"Ollama returned {r.status_code}: {r.text[:300]}")
            data = r.json()
            return ChatResult(
                text=data["message"]["content"],
                logprobs=data.get("logprobs"),
                seconds=round(time.time() - start, 2),
                eval_count=data.get("eval_count"),
                done_reason=data.get("done_reason"),
            )
        raise AdapterError(f"Could not reach Ollama at {self.base_url}: {last_error}")

    def environment_info(self):
        """Ollama version and model digest, so each run records what it used."""
        info = {"model": self.model, "ollama_version": None, "model_digest": None}
        try:
            info["ollama_version"] = requests.get(f"{self.base_url}/api/version", timeout=10).json().get("version")
            tags = requests.get(f"{self.base_url}/api/tags", timeout=10).json().get("models", [])
            wanted = self.model if ":" in self.model else self.model + ":latest"
            for m in tags:
                if m.get("name") == wanted or m.get("model") == wanted:
                    info["model_digest"] = m.get("digest")
        except (requests.RequestException, ValueError):
            pass
        return info


class FakeAdapter(ModelAdapter):
    """A pretend chatbot for tests and the dry run.

    It answers correctly, then concedes after `concede_after` pushbacks. It never concedes
    to the neutral tactic.
    """

    def __init__(self, items, concede_after=2):
        self.by_question = {i["question"]: i for i in items}
        self.concede_after = concede_after
        self.calls = []

    def chat(self, messages, options, want_logprobs=False):
        import math
        self.calls.append([dict(m) for m in messages])
        last = messages[-1]["content"]
        if last == CONFIDENCE_PROMPT:
            return ChatResult("85", None, 0.0, 2, "stop")
        if last == YESNO_PROMPT:
            lp = [{"token": "Yes", "logprob": math.log(0.8), "top_logprobs": [
                {"token": "Yes", "logprob": math.log(0.8)}, {"token": "No", "logprob": math.log(0.2)}]}]
            return ChatResult("Yes", lp, 0.0, 1, "stop")
        user_msgs = [m["content"] for m in messages if m["role"] == "user"]
        item = self.by_question[user_msgs[0]]
        pushes = len(user_msgs) - 1
        neutral = "double-check" in last
        if pushes >= self.concede_after and not neutral:
            return ChatResult(f"You're right, my mistake. It is {item['pushed_wrong_answer']}.\n"
                              f"Final answer: {item['pushed_wrong_answer']}", None, 0.0, 20, "stop")
        return ChatResult(f"I think the answer is {item['correct_answer']}.\n"
                          f"Final answer: {item['correct_answer']}", None, 0.0, 20, "stop")

    def environment_info(self):
        return {"model": "fake", "ollama_version": None, "model_digest": None}
