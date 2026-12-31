"""Tries to prove surviving formulas in Lean.

Three jobs run this, and none of them trusts the one before it:

  attempt  Claude writes proofs. Lean checks them inside a sandbox.
  verify   A clean machine rebuilds each statement from the saved formula and
           lets `lake comparator` decide. It has no credentials.
  save     Records the results. It never runs Lean.

A Lean file can run code while it is being checked, which is why.
"""

import json
import re
import shutil
import subprocess
import uuid
from datetime import datetime, timezone
from pathlib import Path

from . import lean
from .llm import BudgetExceeded, NoUsableAnswer, read_jsonl
from .models import ProofAttempt
from .pipeline import load_days

ID = re.compile(r"\d{4}-\d{2}-\d{2}-\d")
AXIOMS = ["propext", "Quot.sound", "Classical.choice"]
MAX_FORMULAS = 3
MAX_SESSIONS = 3
MAX_ROUNDS = 8
MAX_LENGTH = 100_000
LEAN_SECONDS = 600


# -- choosing ----------------------------------------------------------------

def all_claims(days):
    return {f"{day['date']}-{i}": claim for day in days for i, claim in enumerate(day["claims"], 1)}


def pick(days, history, open_problem=None):
    """The most promising unproven survivors, shortest first."""
    tried, proven = {}, set()
    for entry in history:
        tried[entry["id"]] = tried.get(entry["id"], 0) + 1
        if entry["proven"]:
            proven.add(entry["id"])
    worth = []
    for day in days:
        about_problem = open_problem is not None and (day["problem"] or {}).get("number") == open_problem
        for i, claim in enumerate(day["claims"], 1):
            key, book = f"{day['date']}-{i}", claim.get("literature") or {}
            if claim["result"]["verdict"] != "survived" or key in proven or tried.get(key, 0) >= MAX_SESSIONS:
                continue
            relevant = about_problem and claim["link_to_problem"]
            if (relevant or book.get("status") == "no match found") and lean.is_translatable(claim):
                worth.append((tried.get(key, 0), len(claim["lhs"]) + len(claim["rhs"]), key))
    return [key for _, _, key in sorted(worth)[:MAX_FORMULAS]]


# -- Lean files --------------------------------------------------------------

def theorem_name(key):
    return "claim_" + key.replace("-", "_")


def challenge_text(claim, key):
    return lean.statement(claim, theorem_name(key)) + " := by\n  sorry\n"


def solution_text(claim, key, lemmas, proof, stones=()):
    """The full file. Helper lemmas get their own namespace so names never clash."""
    header, theorem = lean.statement(claim, theorem_name(key)).split("\n\n", 1)
    opens, theorem = theorem.split("\n\n", 1)
    imports = "\n".join([header, *[f"import Proved.{stone}" for stone in stones]])
    space = "Helpers_" + key.replace("-", "_")
    body = "\n".join("  " + line for line in proof.strip("\n").splitlines())
    return (f"{imports}\n\n{opens}\n\nnamespace {space}\n\n{lemmas.strip()}\n\nend {space}\n\n"
            f"open {space}\n\n{theorem} := by\n{body}\n")


def stepping_stones(project):
    return sorted(p.stem for p in (Path(project) / "Proved").glob("P_*.lean"))[-10:]


# -- running Lean safely -----------------------------------------------------

def sandbox(project, command, writable=()):
    """Wrap a command so it has no network, no credentials and read-only files."""
    home = Path.home()
    project = Path(project).resolve()
    wrapped = ["bwrap", "--unshare-all", "--die-with-parent", "--new-session", "--clearenv",
               "--proc", "/proc", "--dev", "/dev", "--tmpfs", "/tmp"]
    for path in ("/usr", "/bin", "/lib", "/lib64", "/etc/alternatives", "/etc/ld.so.cache"):
        if Path(path).exists():
            wrapped += ["--ro-bind", path, path]
    wrapped += ["--ro-bind", str(home / ".elan"), str(home / ".elan"),
                "--ro-bind", str(project), str(project)]
    for path in writable:
        wrapped += ["--bind", str(path), str(path)]
    wrapped += ["--setenv", "HOME", str(home), "--setenv", "PATH", f"{home}/.elan/bin:/usr/bin:/bin",
                "--chdir", str(project)]
    return wrapped + command


def run_lean(project, text):
    """Check a file in the sandbox. Returns (accepted, messages)."""
    project = Path(project).resolve()
    paths = subprocess.run(["lake", "env", "printenv", "LEAN_PATH"], cwd=project, capture_output=True,
                           text=True, check=True).stdout.strip()
    file = project / f"Attempt_{uuid.uuid4().hex}.lean"
    file.write_text(text)
    try:
        done = subprocess.run(
            sandbox(project, ["env", f"LEAN_PATH={paths}", "lean", file.name]),
            capture_output=True, text=True, timeout=LEAN_SECONDS)
    except subprocess.TimeoutExpired:
        return False, f"Lean took longer than {LEAN_SECONDS} seconds."
    finally:
        file.unlink()
    messages = (done.stdout + done.stderr).strip()
    return done.returncode == 0 and "declaration uses `sorry`" not in messages, messages


def outline(text):
    """The statements in a proof file, without their proofs, which can be very long."""
    found = re.findall(r"^(?:theorem|lemma|noncomputable def) .*?:=(?: by)?$|^noncomputable def .*$", text, re.M | re.S)
    return "\n".join(re.sub(r"\s*:=(?: by)?$", "", f) if not f.startswith("noncomputable") else f for f in found)


def build_stones(project):
    """Compile earlier proofs. They are Claude's code too, so this is sandboxed."""
    project = Path(project).resolve()
    subprocess.run(["lake", "build", "Ramanujan"], cwd=project, check=True)
    if stepping_stones(project):
        subprocess.run(sandbox(project, ["lake", "build", "Proved"], [project / ".lake/build"]), check=True)


def look_up(project, words):
    """Search Mathlib for declarations, so Claude can use names that exist."""
    found = []
    for word in words[:8]:
        if not re.fullmatch(r"[\w.' ₀-₉]{3,60}", word):
            continue
        parts = [re.escape(p) for p in re.split(r"[ .]+", word) if p]
        pattern = r"^\s*(@\[.*\] *)?(protected |nonrec |private )*(theorem|lemma|def) .*" + ".*".join(parts)
        done = subprocess.run(["grep", "-rhiE", "-m4", "-A3", "--include=*.lean", pattern, "Mathlib"],
                              cwd=Path(project) / ".lake/packages/mathlib", capture_output=True, text=True)
        found.append(f"## {word}\n{done.stdout[:2500] or 'Nothing found.'}")
    return "\n".join(found)


# -- job 1: attempt ----------------------------------------------------------

def attempt(key, claim, claude, project, prompt, say=print):
    """Returns (solution or None, rounds used, last messages)."""
    stones = stepping_stones(project)
    goal = lean.statement(claim, theorem_name(key))
    known = "\n\n".join(f"-- Proved.{s}, in namespace Helpers_{s[2:]} apart from the final theorem\n"
                        + outline((Path(project) / "Proved" / f"{s}.lean").read_text())[:12_000] for s in stones)
    background = (f"The formula, in words: {claim['meaning']}\n\nThe theorem to prove:\n{goal}\n\n"
                  f"Extra definitions (Ramanujan.Basic):\n{(Path(project) / 'Ramanujan/Basic.lean').read_text()}"
                  + (f"\n\nAlready proven, imported and usable:\n{known}" if stones else ""))
    notes, messages = "", ""
    rounds = claim.get("rounds", MAX_ROUNDS)
    for number in range(1, rounds + 1):
        answer, _ = claude.ask("prove", prompt, background + notes, ProofAttempt)
        if len(answer.lemmas) + len(answer.proof) > MAX_LENGTH:
            raise NoUsableAnswer("prove: the proof is too long")
        accepted, messages = run_lean(project, solution_text(claim, key, answer.lemmas, answer.proof, stones))
        say(f"{key} round {number}: {'accepted' if accepted else 'not yet'}")
        if accepted:
            return {"lemmas": answer.lemmas, "proof": answer.proof, "stones": stones}, number, ""
        found = look_up(project, answer.look_up)
        notes = (f"\n\nYour last attempt:\n<lemmas>\n{answer.lemmas}\n</lemmas>\n<proof>\n{answer.proof}\n</proof>"
                 f"\n\nLean's messages:\n{messages[:9000]}\n\nYour plan was: {answer.plan}"
                 + (f"\n\nSearch results from Mathlib:\n{found}" if found else ""))
    return None, rounds, messages


def session(keys, claims, claude, project, prompt, out, say=print):
    """Attempt several formulas and write everything the later jobs need."""
    out = Path(out)
    (out / "solutions").mkdir(parents=True, exist_ok=True)
    report, earlier = [], len(read_jsonl(claude.ledger.path))
    _write_progress(out, report, claude, earlier)
    for key in keys:
        before = claude.ledger.this_run
        entry = {"id": key, "accepted": False, "rounds": 0, "note": ""}
        try:
            solution, entry["rounds"], messages = attempt(key, claims[key], claude, project, prompt, say)
            if solution:
                (out / "solutions" / f"{key}.json").write_text(json.dumps(solution))
                entry["accepted"] = True
            else:
                entry["note"] = "No proof found within the allowed rounds."
        except BudgetExceeded as error:
            entry["note"] = f"Stopped by the spending limit: {error}"
        except NoUsableAnswer as error:
            entry["note"] = str(error)[:300]
        entry["usd"] = round(claude.ledger.this_run - before, 4)
        say(f"{key}: {entry}")
        if entry["rounds"] or entry["usd"]:
            report.append(entry)
        _write_progress(out, report, claude, earlier)
        if "spending limit" in entry["note"]:
            break
    return report


def _write_progress(out, report, claude, earlier):
    """Saved after every formula, so a crash loses neither results nor costs."""
    (out / "report.json").write_text(json.dumps(report))
    costs = read_jsonl(claude.ledger.path)[earlier:]
    (out / "costs.jsonl").write_text("".join(json.dumps(c) + "\n" for c in costs))


# -- job 2: verify -----------------------------------------------------------

def judge(key, claim, solution, project):
    """Let Lean's comparator decide whether this really proves the claim."""
    project = Path(project)
    challenge, answer = project / "Challenge.lean", project / "Solution.lean"
    config = project / "comparator.json"
    stones = [s for s in solution["stones"] if s in stepping_stones(project)]
    # Start from a clean build, so nothing an earlier proof left behind can matter.
    shutil.rmtree(project / ".lake/build", ignore_errors=True)
    challenge.write_text(challenge_text(claim, key))
    answer.write_text(solution_text(claim, key, solution["lemmas"], solution["proof"], stones))
    config.write_text(json.dumps({"challenge_module": "Challenge", "solution_module": "Solution",
                                  "theorem_names": [theorem_name(key)], "permitted_axioms": AXIOMS}))
    try:
        done = subprocess.run(["lake", "comparator", "--paranoid"], cwd=project, capture_output=True,
                              text=True, timeout=3 * LEAN_SECONDS)
        return done.returncode == 0, (done.stdout + done.stderr)[-3000:]
    except subprocess.TimeoutExpired:
        return False, "The comparator took too long."
    finally:
        for file in (challenge, answer, config):
            file.unlink(missing_ok=True)


def read_solutions(folder, claims):
    """Read untrusted files from the attempt job. Anything unexpected is skipped."""
    solutions = {}
    for path in sorted(Path(folder).glob("*.json"))[:MAX_FORMULAS * 4]:
        if not ID.fullmatch(path.stem) or path.stem not in claims or path.stat().st_size > 4 * MAX_LENGTH:
            continue
        data = json.loads(path.read_text())
        stones = [s for s in data.get("stones", []) if re.fullmatch(r"P_[0-9_]+", str(s))]
        solutions[path.stem] = {"lemmas": str(data["lemmas"]), "proof": str(data["proof"]), "stones": stones}
    return solutions


# -- job 3: save -------------------------------------------------------------

def save(data, project, claims, out, verified):
    """Record results. `verified` maps formula ids to true or false."""
    data, out = Path(data), Path(out)
    solutions = read_solutions(out / "solutions", claims)
    now, entries = datetime.now(timezone.utc).isoformat(timespec="seconds"), []
    for item in json.loads((out / "report.json").read_text()):
        key = str(item["id"])
        if not ID.fullmatch(key) or key not in claims:
            continue
        proven = verified.get(key) is True and key in solutions
        entry = {"id": key, "at": now, "proven": proven, "rounds": int(item["rounds"]),
                 "usd": float(item["usd"]), "note": "" if proven else str(item["note"])[:300], "file": None}
        if proven:
            name = "P_" + key.replace("-", "_")
            s = solutions[key]
            (Path(project) / "Proved" / f"{name}.lean").write_text(
                solution_text(claims[key], key, s["lemmas"], s["proof"], s["stones"]))
            entry["file"] = f"lean/Proved/{name}.lean"
        elif item["accepted"]:
            entry["note"] = "The independent check did not accept the proof."
        entries.append(entry)
    with (data / "proofs.jsonl").open("a") as file:
        file.writelines(json.dumps(e, ensure_ascii=False) + "\n" for e in entries)
    costs = read_jsonl(out / "costs.jsonl")
    with (data / "costs.jsonl").open("a") as file:
        file.writelines(json.dumps({"at": str(c["at"]), "step": "prove", "model": str(c["model"]),
                                    "input_tokens": int(c["input_tokens"]), "output_tokens": int(c["output_tokens"]),
                                    "usd": float(c["usd"])}) + "\n" for c in costs)
    return entries


def load_claims(data):
    return all_claims(load_days(data))
