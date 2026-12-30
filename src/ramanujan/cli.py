"""Commands: problem, run, comment, build."""

import argparse
import json
import sys
from pathlib import Path

from . import issues
from .llm import BudgetExceeded, Ledger, NoUsableAnswer, connect
from .pipeline import Day, load_config, load_days
from .rehearsal import Rehearsal
from .site import build
from .world import next_date

ROOT = Path.cwd()
WORK = ROOT / ".work"


def main():
    parser = argparse.ArgumentParser(prog="ramanujan")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("problem", help="save the current problem from GitHub issues")
    run = commands.add_parser("run", help="simulate the next day")
    run.add_argument("--dry-run", action="store_true", help="use canned replies; costs nothing")
    run.add_argument("--days", type=int, default=1, help="how many days to simulate")
    commands.add_parser("comment", help="post the latest day to its issue")
    make = commands.add_parser("build", help="build the web page into _site")
    make.add_argument("--dry-run", action="store_true", help="build from dry-run days")
    args = parser.parse_args()

    config = load_config(ROOT)
    # Rehearsal days live apart from real ones so they can never be published.
    data = WORK / "rehearsal" if getattr(args, "dry_run", False) else ROOT / "data"

    if args.command == "problem":
        WORK.mkdir(exist_ok=True)
        problem = issues.fetch_problem(config)
        (WORK / "problem.json").write_text(json.dumps(problem))
        print(f"Problem: {problem['title'] if problem else 'none, using his notebook'}")
    elif args.command == "run":
        return _run(config, data, args)
    elif args.command == "comment":
        days = load_days(data)
        if days:
            issues.post_comment(config, days[-1])
            if next_date(config, days) is None:
                issues.announce_end(config)
    elif args.command == "build":
        print(f"Built {build(ROOT, data, config, ROOT / '_site')}")
    return 0


def _run(config, data, args):
    saved = WORK / "problem.json"
    problem = json.loads(saved.read_text()) if saved.exists() else None
    ledger = Ledger(data / "costs.jsonl", config["max_per_run"], config["max_per_month"])
    for _ in range(args.days):
        claude = Rehearsal(len(load_days(data))) if args.dry_run else connect(config, ledger)
        try:
            record = Day(ROOT, data, config, claude, problem).run()
        except (BudgetExceeded, NoUsableAnswer) as error:
            print(f"Stopped without saving a day: {error}", file=sys.stderr)
            return 1
        if record is None:
            print("The story has reached its end.")
            return 0
        verdicts = ", ".join(c["result"]["verdict"] for c in record["claims"])
        print(f"{record['date']}: {len(record['claims'])} claims ({verdicts}); ${ledger.this_run:.2f} so far")
    return 0


if __name__ == "__main__":
    sys.exit(main())
