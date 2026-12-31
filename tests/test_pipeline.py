import json
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from types import SimpleNamespace as NS

import pytest

from ramanujan import issues, world
from ramanujan.llm import BudgetExceeded, Claude, Copilot, Ledger, NoUsableAnswer, read_jsonl
from ramanujan.models import Diary
from ramanujan.pipeline import Day, load_config, load_days
from ramanujan.rehearsal import Rehearsal
from ramanujan.site import _day_json, build

ROOT = Path(__file__).parent.parent
CONFIG = load_config(ROOT)
PROBLEM = {"number": 1, "title": "<b>Sums</b>", "url": "https://github.com/x/y/issues/1", "body": "Find one."}


def live(tmp_path, count=1, claude=None, problem=PROBLEM):
    for i in range(count):
        record = Day(ROOT, tmp_path, CONFIG, claude or Rehearsal(i), problem, seed=i).run()
    return record


def test_a_full_day_is_saved(tmp_path):
    record = live(tmp_path)
    assert [c["result"]["verdict"] for c in record["claims"]] == ["survived", "refuted", "inconclusive", "trivial"]
    folder = tmp_path / "days" / "1919-03-15"
    assert json.loads((folder / "day.json").read_text()) == record
    assert "An AI simulation" in (folder / "journal.md").read_text()
    assert len(read_jsonl(tmp_path / "memory.jsonl")) == 1
    assert sum(s["activity"] == "slate" for s in record["scenes"]) == 1


def test_verdicts_and_memories_carry_over(tmp_path):
    live(tmp_path)
    second = Rehearsal(1)
    record = live(tmp_path, claude=second)
    assert record["date"] == "1919-03-22"
    slate = next(p for step, _, p in second.asked if step == "slate")
    assert "The rope's remainder" in slate and "refuted" in slate and "n = 0" in slate
    assert "1919-03-15: The rope would not leave me" in slate


def test_a_failure_leaves_no_partial_day(tmp_path):
    class Broken(Rehearsal):
        def _diary(self, prompt):
            raise NoUsableAnswer("diary")
    with pytest.raises(NoUsableAnswer):
        live(tmp_path, claude=Broken())
    assert load_days(tmp_path) == [] and not (tmp_path / "memory.jsonl").exists()
    assert live(tmp_path)["date"] == "1919-03-15"


def test_an_earlier_run_is_not_his_past(tmp_path):
    first = live(tmp_path)
    old = tmp_path / "days/1912-03-01"
    (tmp_path / "days/1919-03-15").rename(old)
    (old / "day.json").write_text(json.dumps({**first, "date": "1912-03-01"}))
    memory = tmp_path / "memory.jsonl"
    memory.write_text(memory.read_text().replace('"date": "1919-03-15"', '"date": "1912-03-01"'))
    second = Rehearsal(1)
    assert live(tmp_path, claude=second)["date"] == "1919-03-15"
    slate = next(p for step, _, p in second.asked if step == "slate")
    assert "1912" not in slate and "He reaches India" in slate


def test_he_wears_a_dhoti_again_in_india():
    assert [json.loads(_day_json({"date": d, "scenes": [], "claims": []}))["abroad"]
            for d in ("1913-01-01", "1915-01-01", "1919-03-15")] == [False, True, False]


def test_the_clock_stops_at_the_end():
    assert world.next_date(CONFIG, [{"date": "1920-04-04"}]) == date(1920, 4, 11)
    assert world.next_date(CONFIG, [{"date": "1920-04-11"}]) is None


def test_every_date_has_a_setting():
    import yaml
    timeline = yaml.safe_load((ROOT / "world" / "timeline.yaml").read_text())
    days, seen = [], []
    while (today := world.next_date(CONFIG, days)):
        found = world.setting(timeline, today, 7)
        assert found["places"]
        seen += found["events"]
        days.append({"date": today.isoformat()})
    assert len(days) == 58 and "He reaches India. (MT)" in seen
    # Every event between a week before the start and the end is shown on some day.
    story = [e for e in timeline["events"]
             if CONFIG["start_date"] - timedelta(days=7) < e["date"] <= CONFIG["end_date"]]
    assert len(seen) == len(story) == 2


def test_scenes_stay_in_the_right_country():
    scene = {"place": "trinity_court", "weather": "snow"}
    assert world.keep_in_world(scene, ["home_madras", "beach"]) == {"place": "home_madras", "weather": "clear"}


def test_only_the_owner_can_set_problems():
    def issue(number, login):
        return {"number": number, "title": "t", "body": "b", "url": "u", "author": {"login": login}}
    assert issues.choose_problem([issue(1, "stranger")], "AllAboutEE") is None
    assert issues.choose_problem([issue(1, "stranger"), issue(5, "AllAboutEE"), issue(3, "allaboutee")],
                                 "AllAboutEE")["number"] == 3


def test_comments_never_notify_people(tmp_path):
    record = live(tmp_path)
    record["dream"]["narrative"] = "ask @someone"
    assert "@someone" not in issues.comment_text(record)


# -- spending ----------------------------------------------------------------

def reply(text='{"entry": "a", "motif": "b"}', stop="end_turn"):
    usage = NS(input_tokens=1000, output_tokens=10_000, cache_creation_input_tokens=0,
               cache_read_input_tokens=0, server_tool_use=None)
    return NS(stop_reason=stop, model="claude-opus-5-6", usage=usage, content=[NS(type="text", text=text)])


def claude_with(tmp_path, replies, per_run=3.0, per_month=60.0):
    sent = []
    def create(**kwargs):
        sent.append(kwargs)
        return replies.pop(0)
    client = NS(beta=NS(messages=NS(create=create)))
    ledger = Ledger(tmp_path / "costs.jsonl", per_run, per_month, datetime(2027, 1, 5, tzinfo=timezone.utc))
    return Claude(CONFIG, ledger, client), sent


def test_costs_are_recorded(tmp_path):
    claude, _ = claude_with(tmp_path, [reply()])
    claude.ask("diary", "s", "p", Diary)
    assert read_jsonl(tmp_path / "costs.jsonl")[0]["usd"] == pytest.approx(0.204)


def test_run_limit_stops_before_the_call(tmp_path):
    claude, sent = claude_with(tmp_path, [reply() for _ in range(9)], per_run=0.8)
    with pytest.raises(BudgetExceeded):
        for _ in range(9):
            claude.ask("diary", "s", "p", Diary)
    assert len(sent) == 3 and claude.ledger.this_run < 0.8


def test_month_limit_counts_earlier_runs_this_month_only(tmp_path):
    lines = [{"at": "2026-12-31T00:00:00+00:00", "usd": 500}, {"at": "2027-01-02T00:00:00+00:00", "usd": 59.9}]
    (tmp_path / "costs.jsonl").write_text("\n".join(map(json.dumps, lines)))
    claude, sent = claude_with(tmp_path, [reply()])
    with pytest.raises(BudgetExceeded, match="monthly"):
        claude.ask("diary", "s", "p", Diary)
    assert not sent


def test_a_bad_answer_is_retried_once_and_still_paid_for(tmp_path):
    claude, _ = claude_with(tmp_path, [reply(stop="schema_enforcement_failed"), reply()])
    assert claude.ask("diary", "s", "p", Diary)[0].motif == "b"
    assert len(read_jsonl(tmp_path / "costs.jsonl")) == 2
    claude, _ = claude_with(tmp_path, [reply("{"), reply("{")])
    with pytest.raises(NoUsableAnswer):
        claude.ask("diary", "s", "p", Diary)


def copilot_with(tmp_path, outcomes, per_run=3.0):
    sent = []
    def run(command, **kwargs):
        sent.append((command, kwargs))
        text, code, credits = outcomes.pop(0)
        if credits is not None:
            Path(command[command.index("--usage-output-file") + 1]).write_text(json.dumps(
                {"totalNanoAiu": credits * 1e9,
                 "modelMetrics": {"m": {"usage": {"inputTokens": 5, "outputTokens": 7}}}}))
        kind = "assistant.message" if code == 0 else "session.error"
        lines = [{"type": "tool.execution_complete", "data": {"result": {"content": "https://found.example/a"}}},
                 {"type": kind, "data": {"content": text, "message": text}}]
        return NS(returncode=code, stdout="noise\n" + "\n".join(map(json.dumps, lines)), stderr="")
    ledger = Ledger(tmp_path / "costs.jsonl", per_run, 60, datetime(2027, 1, 5, tzinfo=timezone.utc))
    return Copilot(CONFIG, ledger, run), sent


def test_copilot_answers_and_costs(tmp_path, monkeypatch):
    monkeypatch.setenv("GH_TOKEN", "private")
    good = '```json\n{"entry": "a", "motif": "b"}\n```'
    claude, sent = copilot_with(tmp_path, [("not json", 0, 4), (good, 0, 6)])
    answer, evidence = claude.ask("diary", "s", "p", Diary)
    assert answer.motif == "b" and "https://found.example/a" in str(evidence)
    assert sum(e["usd"] for e in read_jsonl(tmp_path / "costs.jsonl")) == pytest.approx(0.10)
    command, options = sent[0]
    assert "--available-tools=" in command and "--disable-builtin-mcps" in command
    assert command[command.index("--max-ai-credits") + 1] == "300"
    assert "GH_TOKEN" not in options["env"]


def test_copilot_failure_without_a_usage_report_counts_as_the_worst_case(tmp_path):
    claude, _ = copilot_with(tmp_path, [("model is not available", 1, None)])
    with pytest.raises(NoUsableAnswer, match="not available"):
        claude.ask("diary", "s", "p", Diary)
    assert claude.ledger.this_run > 0.3


BLOCKED = ("The model returned no content because the response was blocked by content filtering.", 0, 5)
GOOD = ('{"entry": "a", "motif": "b"}', 0, 5)
models_of = lambda sent: [c[c.index("--model") + 1] for c, _ in sent]


def test_a_blocked_reply_goes_to_the_first_backup_model(tmp_path):
    claude, sent = copilot_with(tmp_path, [BLOCKED, GOOD])
    claude.config = {**claude.config, "effort": {"diary": "high"}}
    assert claude.ask("diary", "s", "p", Diary)[0].motif == "b"
    assert models_of(sent) == ["claude-opus-5.6", "claude-opus-5.5"]
    assert [c[c.index("--reasoning-effort") + 1] for c, _ in sent] == ["high", "medium"]


def test_blocked_twice_goes_to_the_second_backup_model(tmp_path):
    claude, sent = copilot_with(tmp_path, [BLOCKED, BLOCKED, GOOD])
    assert claude.ask("diary", "s", "p", Diary)[0].motif == "b"
    assert models_of(sent) == ["claude-opus-5.6", "claude-opus-5.5", "claude-sonnet-5.6"]


def test_blocked_on_every_model_stops_and_counts_every_call(tmp_path):
    claude, sent = copilot_with(tmp_path, [BLOCKED] * 5)
    with pytest.raises(NoUsableAnswer, match="every model"):
        claude.ask("diary", "s", "p", Diary)
    assert models_of(sent)[-2:] == ["claude-sonnet-5.5", "claude-haiku-5.5"]
    assert sum(e["usd"] for e in read_jsonl(tmp_path / "costs.jsonl")) == pytest.approx(0.25)


def test_copilot_respects_the_run_limit(tmp_path):
    claude, sent = copilot_with(tmp_path, [], per_run=0.2)
    with pytest.raises(BudgetExceeded):
        claude.ask("diary", "s", "p", Diary)
    assert not sent


# -- the page ----------------------------------------------------------------

def test_page_escapes_text_from_claude(tmp_path):
    live(tmp_path)
    path = tmp_path / "days/1919-03-15/day.json"
    nasty = "</script><script>alert(1)</script>"
    path.write_text(path.read_text().replace("Every fifth lamp has gone out.", nasty)
                    .replace("Lamps in fives", nasty).replace("The rope uncoils", nasty))
    build(ROOT, tmp_path, CONFIG, tmp_path / "out")
    for page in (tmp_path / "out").rglob("*.html"):
        assert "<script>alert" not in page.read_text() and "<b>Sums" not in page.read_text()


def test_page_builds_with_no_days(tmp_path):
    build(ROOT, tmp_path, CONFIG, tmp_path / "out")
    assert "He has not dreamed yet" in (tmp_path / "out/index.html").read_text()


def test_donate_panel(tmp_path):
    def front(url):
        build(ROOT, tmp_path, CONFIG | {"kofi_url": url}, tmp_path / "out")
        return (tmp_path / "out/index.html").read_text()
    assert "Fund his next day" not in front("")
    assert "Fund his next day" not in front("https://example.com/ko-fi.com/")
    assert "$0.00" in front("https://ko-fi.com/me")
    live(tmp_path)
    (tmp_path / "costs.jsonl").write_text('{"at": "2027-01-01", "usd": 1.5}\n')
    (tmp_path / "funding.yaml").write_text("raised_usd: 10\nupdated: 2027-01-02\n")
    page = front("https://ko-fi.com/me")
    assert 'href="https://ko-fi.com/me"' in page
    assert "<dd>$1.50</dd>" in page and "<dd>6</dd>" in page and "2027-01-02" in page


def test_every_backup_model_has_a_price():
    from ramanujan.llm import PRICES
    assert all(m in PRICES for m in [CONFIG["models"]["copilot"], *CONFIG["copilot_backups"]])


def test_a_reply_cut_short_twice_moves_on_to_the_next_model(tmp_path):
    cut = ('{"entry": "a", "mot', 0, 5)
    claude, sent = copilot_with(tmp_path, [cut, cut, GOOD])
    assert claude.ask("diary", "s", "p", Diary)[0].motif == "b"
    assert models_of(sent) == ["claude-opus-5.6", "claude-opus-5.6", "claude-opus-5.5"]
    claude, sent = copilot_with(tmp_path, [cut] * 4)
    with pytest.raises(NoUsableAnswer, match="wrong shape"):
        claude.ask("diary", "s", "p", Diary)
    assert models_of(sent) == ["claude-opus-5.6"] * 2 + ["claude-opus-5.5"] * 2
