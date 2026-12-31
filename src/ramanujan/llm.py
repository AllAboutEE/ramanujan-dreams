"""The only module that calls Claude. It also counts every dollar."""

import json
import os
import subprocess
import tempfile
import time
from datetime import datetime, timezone
from pathlib import Path
from types import SimpleNamespace

import anthropic
from pydantic import ValidationError

# US dollars per million tokens: input, output, cache write, cache read.
PRICES = {
    "claude-opus-5-6": (4.00, 20.00, 5.00, 0.20),
    "claude-opus-5-5": (4.00, 20.00, 5.00, 0.20),
    "claude-opus-5.6": (4.00, 20.00, 5.00, 0.20),
    "claude-opus-5.5": (4.00, 20.00, 5.00, 0.20),
    "claude-sonnet-5.6": (2.00, 10.00, 2.50, 0.10),
    "claude-sonnet-5.5": (2.00, 10.00, 2.50, 0.10),
    "claude-haiku-5.5": (0.50, 2.50, 0.625, 0.05),  # its price for long requests, the higher one
}
FALLBACK_PRICE = (10.00, 50.00, 12.50, 1.00)  # used for any other model, on the high side
SEARCH_PRICE = 0.01
MAX_TOKENS = 16000
MAX_SEARCHES = 8


class BudgetExceeded(RuntimeError):
    """The next call might not fit within a spending limit."""


class Blocked(RuntimeError):
    """A safety filter withheld the reply."""


class NoUsableAnswer(RuntimeError):
    """Claude did not return a complete answer in the right shape."""


class Ledger:
    """Appends each call's cost to a file, including calls in failed runs."""

    def __init__(self, path, per_run, per_month, now=None, proofs=False):
        """Proofs and simulated days have separate monthly limits, so neither can use up the other's."""
        self.path, self.per_run, self.per_month = Path(path), per_run, per_month
        self.now = now or datetime.now(timezone.utc)
        self.this_run = 0.0
        month = self.now.strftime("%Y-%m")
        self.this_month = sum(e["usd"] for e in read_jsonl(self.path) 
                              if e["at"].startswith(month) and (e.get("step") == "prove") == proofs)

    def reserve(self, worst_case):
        if self.this_run + worst_case > self.per_run:
            raise BudgetExceeded(f"run limit of ${self.per_run:.2f} reached "
                                 f"(${self.this_run:.2f} spent)")
        if self.this_month + worst_case > self.per_month:
            raise BudgetExceeded(f"monthly limit of ${self.per_month:.2f} reached "
                                 f"(${self.this_month:.2f} spent)")

    def remaining(self):
        return min(self.per_run - self.this_run, self.per_month - self.this_month)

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


def day_ledger(path, config):
    return Ledger(path, config["max_per_run"], config["max_per_month"] - config["max_proofs_per_month"])


def proof_ledger(path, config):
    return Ledger(path, config["max_per_proof_session"], config["max_proofs_per_month"], proofs=True)


def connect(config, ledger):
    return {"copilot": Copilot, "anthropic": Claude}[config["provider"]](config, ledger)


def worst_case(model, text_length, search, longest=MAX_TOKENS):
    """The most one call could plausibly cost, in dollars."""
    price = PRICES.get(model, FALLBACK_PRICE)
    tokens_in = text_length / 2 + 5000 + (60_000 if search else 0)
    searches = MAX_SEARCHES * SEARCH_PRICE if search else 0
    return (tokens_in * price[0] + longest * price[1]) / 1_000_000 + searches


class Copilot:
    """Runs Claude through GitHub Copilot's command-line tool.

    Copilot is built to work on code, so it is given an empty folder and no
    tools, apart from web search for the literature step.
    """

    TIME_LIMIT = 900
    CREDIT = 0.01
    LONGEST_ANSWER = 45_000  # tokens; the longest seen so far was about 41,000
    LONGEST_PROOF = 90_000  # the longest seen so far was about 82,000
    BLOCK_NOTICE = "the response was blocked by content filtering"
    SMALLEST_CAP = 30  # credits; Copilot does not accept less
    MOST_MISSHAPEN = 4  # badly shaped answers in one step, over all models

    def __init__(self, config, ledger, run=subprocess.run):
        self.config, self.ledger, self.run = config, ledger, run
        self.model = config["models"]["copilot"]

    def ask(self, step, system, prompt, shape, search=False):
        schema = json.dumps(anthropic.transform_schema(shape))
        text = (f"This is a writing and mathematics task, not a coding task.\n\n{system}\n\n---\n\n{prompt}"
                f"\n\n---\n\nReply with one JSON object and nothing else: no introduction and no code "
                f"fence. It must match this JSON schema exactly:\n{schema}")
        # A blocked reply moves on to the next model. A badly shaped one is asked again once,
        # then also moves on: filters sometimes cut a reply short without saying so.
        models, misshapen, total = [self.model, *self.config["copilot_backups"]], 0, 0
        while models and total < self.MOST_MISSHAPEN:
            try:
                answer, evidence = self._call(step, models[0], text, search)
            except Blocked:
                models.pop(0)
                misshapen = 0
                if not models:
                    raise NoUsableAnswer(f"{step}: blocked by a safety filter on every model") from None
                continue
            found = _find_answer(answer, shape)
            if found is not None:
                return found, evidence
            self._keep_unreadable(step, answer)
            misshapen, total = misshapen + 1, total + 1
            if misshapen == 2:
                models.pop(0)
                misshapen = 0
        raise NoUsableAnswer(f"{step}: answer had the wrong shape")

    def _keep_unreadable(self, step, answer):
        """Saved outside the published data, to help find out what went wrong."""
        folder = Path(".work/unreadable")
        folder.mkdir(parents=True, exist_ok=True)
        (folder / f"{step}-{time.time_ns()}.txt").write_text(answer)

    def _call(self, step, model, text, search):
        # Copilot does not limit the length of an answer, and hard maths can run long.
        reserve = worst_case(model, len(text), search,
                             self.LONGEST_PROOF if step == "prove" else self.LONGEST_ANSWER)
        effort = self.config["effort"][step]
        if model != self.model and effort != "low":
            effort = self.config["copilot_backup_effort"]
        self.ledger.reserve(reserve)
        cap = max(self.SMALLEST_CAP, int(self.ledger.remaining() / self.CREDIT))
        with tempfile.TemporaryDirectory() as folder:
            empty, usage_file = Path(folder, "empty"), Path(folder, "usage.json")
            empty.mkdir()
            command = [
                "copilot", "-p", text, "--model", model,
                "--reasoning-effort", effort,
                "--max-ai-credits", str(cap), "--usage-output-file", str(usage_file),
                "--output-format", "json", "--no-custom-instructions", "--no-ask-user",
                "--no-auto-update", "--no-color", "--sync-session=off",
                *(["--available-tools=web_search", "--allow-tool=github-mcp-server(web_search)"]
                  if search else ["--available-tools=", "--disable-builtin-mcps"]),
            ]
            keep = ("PATH", "HOME", "USER", "COPILOT_GITHUB_TOKEN", "GITHUB_TOKEN")
            environment = {k: os.environ[k] for k in keep if k in os.environ}
            environment["COPILOT_HOME"] = str(Path(folder, "home"))
            events, problem = [], ""
            try:
                done = self.run(command, cwd=empty, env=environment, capture_output=True, text=True,
                                timeout=self.TIME_LIMIT)
                events = _events(done.stdout)
                if done.returncode != 0:
                    problem = next((e["data"].get("message", "") for e in events
                                    if e["type"] == "session.error"), "") or done.stderr.strip()[-300:]
                    problem = problem or f"exit code {done.returncode}"
            except subprocess.TimeoutExpired:
                problem = f"took longer than {self.TIME_LIMIT} seconds"
            self._record(step, model, usage_file, reserve)
        if problem:
            raise NoUsableAnswer(f"{step}: Copilot failed: {problem}")
        messages = [e["data"]["content"] for e in events
                    if e["type"] == "assistant.message" and e["data"].get("content")]
        if messages and self.BLOCK_NOTICE in messages[-1]:
            raise Blocked
        evidence = [SimpleNamespace(type="search", content=json.dumps(e["data"].get("result")))
                    for e in events if e["type"] == "tool.execution_complete"]
        return (messages[-1] if messages else ""), evidence

    def _record(self, step, model, usage_file, reserve):
        try:
            usage = json.loads(usage_file.read_text())
            dollars = usage["totalNanoAiu"] / 1e9 * self.CREDIT
            used = [m["usage"] for m in usage["modelMetrics"].values()]
            tokens = SimpleNamespace(input_tokens=sum(u["inputTokens"] for u in used),
                                     output_tokens=sum(u["outputTokens"] for u in used))
        except (OSError, ValueError, KeyError):
            # No usage report. Assume the worst so the limits still hold.
            dollars, tokens = reserve, SimpleNamespace(input_tokens=0, output_tokens=0)
        self.ledger.record(step, model, dollars, tokens)


def _events(text):
    events = []
    for line in text.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            continue
        if isinstance(event, dict) and "type" in event and isinstance(event.get("data"), dict):
            events.append(event)
    return events


def _find_answer(text, shape):
    """The last JSON object of the right shape, ignoring any text or braces around it."""
    decoder, start, found = json.JSONDecoder(strict=False), 0, None
    while (start := text.find("{", start)) != -1:
        try:
            value, end = decoder.raw_decode(text, start)
            found = shape.model_validate(value)
            start = end
        except ValueError:  # includes pydantic's ValidationError
            start += 1
    return found


class Claude:
    """Runs Claude through the Anthropic API."""

    def __init__(self, config, ledger, client=None):
        self.config, self.ledger = config, ledger
        self.model = config["models"]["anthropic"]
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
            size = len(system) + sum(len(str(m["content"])) for m in messages)
            self.ledger.reserve(worst_case(self.model, size, search))
            response = self.client.beta.messages.create(
                model=self.model,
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
