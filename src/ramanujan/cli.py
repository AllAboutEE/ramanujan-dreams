"""Commands: problem, run, comment, comment-proofs, build, prove, verify, save-proofs."""

import argparse
import json
import os
import sys
from pathlib import Path

from . import issues, pilot, prover
from .llm import BudgetExceeded, NoUsableAnswer, connect, day_ledger, proof_ledger, read_jsonl
from .pipeline import Day, load_config, load_days
from .rehearsal import Rehearsal
from .site import build
from .world import next_date

ROOT = Path.cwd()
WORK = ROOT / ".work"
LEAN = ROOT / "lean"
PROOFS = WORK / "proofs"


def main():
    parser = argparse.ArgumentParser(prog="ramanujan")
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("problem", help="save the current problem from GitHub issues")
    run = commands.add_parser("run", help="simulate the next day")
    run.add_argument("--dry-run", action="store_true", help="use canned replies; costs nothing")
    run.add_argument("--days", type=int, default=1, help="how many days to simulate")
    commands.add_parser("comment", help="post the latest day to its issue")
    commands.add_parser("comment-proofs", help="post new proofs to their issues")
    make = commands.add_parser("build", help="build the web page into _site")
    make.add_argument("--dry-run", action="store_true", help="build from dry-run days")
    for name, text in (("prove", "try to prove surviving formulas"), ("verify", "check those proofs independently"),
                       ("save-proofs", "record the checked results")):
        step = commands.add_parser(name, help=text)
        step.add_argument("--pilot", action="store_true", help="use known results instead of his formulas")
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
    elif args.command == "comment-proofs":
        days = load_days(data)
        for key in json.loads((WORK / "proven.json").read_text()):
            day = next(d for d in days if key.startswith(d["date"]))
            claim = day["claims"][int(key.rsplit("-", 1)[1]) - 1]
            issues.post_proof(config, claim, day["problem"], claim["proof"])
    elif args.command == "build":
        print(f"Built {build(ROOT, data, config, ROOT / '_site')}")
    elif args.command == "prove":
        return _prove(config, data, args.pilot)
    elif args.command == "verify":
        return _verify(data, args.pilot)
    elif args.command == "save-proofs":
        return _save_proofs(config, data)
    return 0


def _run(config, data, args):
    saved = WORK / "problem.json"
    problem = json.loads(saved.read_text()) if saved.exists() else None
    ledger = day_ledger(data / "costs.jsonl", config)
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


def _prove(config, data, piloting):
    days = load_days(data)
    if piloting:
        claims, keys = pilot.CLAIMS, list(pilot.CLAIMS)
    else:
        problem = issues.fetch_problem(config)
        claims = prover.all_claims(days)
        keys = prover.pick(days, read_jsonl(data / "proofs.jsonl"), problem and problem["number"])
    print(f"Chosen: {', '.join(keys) or 'nothing to prove'}")
    ledger = proof_ledger(data / "costs.jsonl", config)
    prover.build_stones(LEAN)
    prover.session(keys, claims, connect(config, ledger), LEAN, (ROOT / "prompts/prove.md").read_text(), PROOFS)
    return 0


def _verify(data, piloting):
    claims = pilot.CLAIMS if piloting else prover.all_claims(load_days(data))
    results = {}
    for key, solution in prover.read_solutions(PROOFS / "solutions", claims).items():
        results[key], messages = prover.judge(key, claims[key], solution, LEAN)
        print(f"{key}: {'PROVEN' if results[key] else 'rejected'}\n{messages}\n")
    if "GITHUB_OUTPUT" in os.environ:
        with open(os.environ["GITHUB_OUTPUT"], "a") as file:
            file.write(f"verified={json.dumps(results)}\n")
    if piloting:
        wrong = [k for k, ok in results.items() if ok and k in pilot.FALSE]
        print(f"Pilot: {sum(results.values())} of {len(claims) - len(pilot.FALSE)} known results proven")
        if wrong:
            print(f"A FALSE formula was accepted: {wrong}")
            return 1
    return 0


def _save_proofs(config, data):
    days = load_days(data)
    claims, verified = prover.all_claims(days), json.loads(os.environ.get("VERIFIED") or "{}")
    problems = {f"{d['date']}-{i}": d["problem"] for d in days for i, _ in enumerate(d["claims"], 1)}
    entries = prover.save(data, LEAN, claims, PROOFS, verified)
    # The comments go out later, once the proofs themselves are on GitHub.
    (WORK / "proven.json").write_text(json.dumps([e["id"] for e in entries if e["proven"] and problems[e["id"]]]))
    print(f"{len(entries)} attempts saved, {sum(e['proven'] for e in entries)} proven")
    return 0


if __name__ == "__main__":
    sys.exit(main())
