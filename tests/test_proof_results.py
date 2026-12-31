import json
from datetime import date, datetime, timezone

import pytest

from ramanujan.llm import BudgetExceeded, day_ledger, proof_ledger
from ramanujan.pipeline import Day, load_days, shown_verdict, verdict_label
from ramanujan.site import build
from test_lean import day
from test_checker import claim

CONFIG = {"max_per_run": 3, "max_per_month": 60, "max_per_proof_session": 5, "max_proofs_per_month": 20,
          "repo": "a/b", "kofi_url": ""}


@pytest.fixture
def data(tmp_path):
    record = day("1912-03-01", (claim("pi", ">", "3"), "survived", "no match found"), (claim("e", ">", "2"), "survived", None))
    for c in record["claims"]:
        c["title"], c["result"] = "T", {**c["result"], "latex": "x", "reason": "r", "counterexample": None}
        c["literature"] = None
    record |= {"written_at": "2026-12-01T00:00:00+00:00", "period": "p", "scenes": [], "waking_note": "w",
               "dream": {"narrative": "n"}, "diary": {"entry": "e", "motif": "m"},
               "problem": {"number": 1, "title": "t", "url": "https://x"}}
    folder = tmp_path / "data/days/1912-03-01"
    folder.mkdir(parents=True)
    (folder / "day.json").write_text(json.dumps(record))
    entries = [{"id": "1912-03-01-1", "at": "2026-12-05T00:00:00+00:00", "proven": True, "file": "lean/Proved/P.lean"},
               {"id": "1912-03-01-2", "at": "2026-12-05T00:00:00+00:00", "proven": False, "file": None}]
    (tmp_path / "data/proofs.jsonl").write_text("".join(json.dumps(e) + "\n" for e in entries))
    return tmp_path / "data"


def test_proven_formulas_are_marked_everywhere(data, tmp_path):
    claims = load_days(data)[0]["claims"]
    assert [shown_verdict(c) for c in claims] == ["proven", "survived"] and verdict_label(claims[0]) == "proven"
    page = build(".", data, CONFIG, tmp_path / "site").read_text()
    assert "https://github.com/a/b/blob/main/lean/Proved/P.lean" in page
    assert 'data-filter="proven"' in page and '"verdict": "proven"' in page


@pytest.mark.parametrize("today, messenger", [("1912-04-01", "Narayana Aiyar"), ("1913-06-01", "letter from G. H. Hardy"),
                                              ("1915-01-01", "Hardy has gone over"), ("1919-06-01", "letter from G. H. Hardy")])
def test_proof_news_reaches_him_through_the_right_person(data, today, messenger):
    life = Day(".", data, CONFIG, None)
    life.today = date.fromisoformat(today)
    news = life._proof_news()
    assert messenger in news and "certain now" in news and "no proof has been found yet" in news


def test_old_proof_news_is_not_repeated(data):
    text = (data / "days/1912-03-01/day.json").read_text().replace("2026-12-01", "2026-12-09")
    (data / "days/1912-03-01/day.json").write_text(text)
    life = Day(".", data, CONFIG, None)
    life.today = date(1913, 6, 1)
    assert life._proof_news() == ""


def test_proofs_and_days_have_separate_monthly_limits(tmp_path):
    path, now = tmp_path / "costs.jsonl", datetime.now(timezone.utc).isoformat()
    path.write_text("".join(json.dumps({"at": now, "step": s, "usd": u}) + "\n" for s, u in (("prove", 19.5), ("dream", 5))))
    day_ledger(path, CONFIG).reserve(3)
    with pytest.raises(BudgetExceeded, match="monthly"):
        proof_ledger(path, CONFIG).reserve(1)
    path.write_text(json.dumps({"at": now, "step": "dream", "usd": 39.5}) + "\n")
    proof_ledger(path, CONFIG).reserve(5)
    with pytest.raises(BudgetExceeded, match="monthly"):
        day_ledger(path, CONFIG).reserve(1)
    with pytest.raises(BudgetExceeded, match="run limit"):
        proof_ledger(path, CONFIG).reserve(5.01)
