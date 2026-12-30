"""The only module that calls Claude. It also counts every dollar."""

import json
from datetime import datetime, timezone
from pathlib import Path

import anthropic
from pydantic import ValidationError

# US dollars per million tokens: input, output, cache write, cache read.
PRICES = {
    "claude-opus-5-6": (4.00, 20.00, 5.00, 0.20),
    "claude-opus-5-5": (4.00, 20.00, 5.00, 0.20),
}
FALLBACK_PRICE = (10.00, 50.00, 12.50, 1.00)  # used for any other model, on the high side
SEARCH_PRICE = 0.01
MAX_TOKENS = 16000
MAX_SEARCHES = 8


class BudgetExceeded(RuntimeError):
    """The next call might not fit within a spending limit."""


class NoUsableAnswer(RuntimeError):
    """Claude did not return a complete answer in the right shape."""


class Ledger:
    """Appends each call's cost to a file, including calls in failed runs."""

    def __init__(self, path, per_run, per_month, now=None):
        self.path, self.per_run, self.per_month = Path(path), per_run, per_month
        self.now = now or datetime.now(timezone.utc)
        self.this_run = 0.0
        month = self.now.strftime("%Y-%m")
        self.this_month = sum(e["usd"] for e in read_jsonl(self.path) if e["at"].startswith(month))

    def reserve(self, worst_case):
        if self.this_run + worst_case > self.per_run:
            raise BudgetExceeded(f"run limit of ${self.per_run:.2f} reached "
                                 f"(${self.this_run:.2f} spent)")
        if self.this_month + worst_case > self.per_month:
            raise BudgetExceeded(f"monthly limit of ${self.per_month:.2f} reached "
                                 f"(${self.this_month:.2f} spent)")

    def record(self, step, model, usd, usage):
        self.this_run += usd
        self.this_month += usd
        self.path.parent.mkdir(parents=True, exist_ok=True)
        entry = {"at": self.now.isoformat(timespec="seconds"), "step": step, "model": model,
                 "input_tokens": usage.input_tokens, "output_tokens": usage.output_tokens,
                 "usd": round(usd, 5)}
        with self.path.open("a") as file:
            file.write(json.dumps(entry) + "\n")


def read_jsonl(path):
    path = Path(path)
    if not path.exists():
        return []
    return [json.loads(line) for line in path.read_text().splitlines() if line.strip()]


def cost_of(model, usage):
    price = PRICES.get(model, FALLBACK_PRICE)
    searches = getattr(usage.server_tool_use, "web_search_requests", 0) or 0
    tokens = (usage.input_tokens, usage.output_tokens,
              usage.cache_creation_input_tokens or 0, usage.cache_read_input_tokens or 0)
    return sum(n * p for n, p in zip(tokens, price)) / 1_000_000 + searches * SEARCH_PRICE


class Claude:
    def __init__(self, config, ledger, client=None):
        self.config, self.ledger = config, ledger
        self.client = client or anthropic.Anthropic()

    def ask(self, step, system, prompt, shape, search=False):
        """Ask one question and return (answer in the given shape, raw content)."""
        problem = ""
        for _ in range(2):
            response = self._call(step, system, prompt, shape, search)
            if response.stop_reason == "refusal":
                raise NoUsableAnswer(f"{step}: Claude declined the request")
            if response.stop_reason == "end_turn":
                texts = [b.text for b in response.content if b.type == "text"]
                try:
                    return shape.model_validate_json(texts[-1] if texts else ""), response.content
                except ValidationError:
                    problem = "answer had the wrong shape"
            else:
                problem = f"stopped early ({response.stop_reason})"
        raise NoUsableAnswer(f"{step}: {problem}")

    def _call(self, step, system, prompt, shape, search):
        messages = [{"role": "user", "content": prompt}]
        extra = {}
        if search:
            extra["tools"] = [{"type": "web_search_20260318", "name": "web_search",
                               "max_uses": MAX_SEARCHES}]
        for _ in range(4):
            self.ledger.reserve(self._worst_case(system, messages, search))
            response = self.client.beta.messages.create(
                model=self.config["model"],
                max_tokens=MAX_TOKENS,
                system=system,
                messages=messages,
                thinking={"type": "adaptive"},
                output_config={
                    "effort": self.config["effort"][step],
                    "format": {"type": "json_schema", "schema": anthropic.transform_schema(shape)},
                },
                betas=["server-side-fallback-2026-07-01"],
                fallbacks="default",
                **extra,
            )
            self.ledger.record(step, response.model, cost_of(response.model, response.usage),
                               response.usage)
            if response.stop_reason != "pause_turn":
                break
            # A long search paused. Send the turn back unchanged so it can go on.
            messages = [*messages, {"role": "assistant", "content": response.content}]
        return response

    def _worst_case(self, system, messages, search):
        price = PRICES.get(self.config["model"], FALLBACK_PRICE)
        size = len(system) + sum(len(str(m["content"])) for m in messages)
        tokens_in = size / 2 + 3000 + (60_000 if search else 0)
        searches = MAX_SEARCHES * SEARCH_PRICE if search else 0
        return (tokens_in * price[0] + MAX_TOKENS * price[1]) / 1_000_000 + searches
