"""One simulated day: live, dream, wake, test, remember."""

import json
import os
import random
import shutil
from datetime import datetime, timezone
from pathlib import Path

import yaml

from . import checker, papers, world
from .formula import FormulaError
from .llm import BudgetExceeded, NoUsableAnswer, read_jsonl
from .models import DayPlan, Diary, Dream, Literature, Queries, Scene, Waking

MAX_CLAIMS = 5
# He reached India again on 13 March 1919 (MacTutor).
HOME_AGAIN = "1919-03-13"
NOTEBOOK = "No letter has come. He is following his own notebook, picking up whatever nags at him most."


def load_config(root):
    return yaml.safe_load((Path(root) / "config.yaml").read_text())


def load_days(data):
    """All saved days. Proofs are added here, so the saved days are never rewritten."""
    days = [json.loads(p.read_text()) for p in sorted((Path(data) / "days").glob("*/day.json"))]
    proofs = {p["id"]: p for p in read_jsonl(Path(data) / "proofs.jsonl") if p["proven"]}
    for day in days:
        for i, claim in enumerate(day["claims"], 1):
            claim["proof"] = proofs.get(f"{day['date']}-{i}")
    return days


class Day:
    def __init__(self, root, data, config, claude, problem=None, seed=None, search=papers.search):
        self.search = search
        self.root, self.data, self.config, self.claude = Path(root), Path(data), config, claude
        self.problem = problem
        # Only this story's days are his past. Days from an earlier run stay on the page.
        start = str(config.get("start_date", ""))
        self.days = [d for d in load_days(data) if d["date"] >= start]
        self.memories = [m for m in read_jsonl(self.data / "memory.jsonl") if m["date"] >= start]
        self.seed = seed if seed is not None else random.SystemRandom().randrange(2**32)
        self.rng = random.Random(self.seed)

    def prompt(self, name):
        return (self.root / "prompts" / f"{name}.md").read_text()

    def run(self):
        """Simulate the next day and save it. Returns the record, or None at the end."""
        today = world.next_date(self.config, self.days)
        if today is None:
            return None
        timeline = yaml.safe_load((self.root / "world" / "timeline.yaml").read_text())
        self.setting = world.setting(timeline, today, self.config["days_per_run"])
        self.today = today

        scenes = self._live()
        stuck = next((s["stuck_on"] for s in scenes if s["stuck_on"]), None)
        dream = self._dream(scenes, stuck)
        waking = self._wake(dream)
        claims = [{**c, "result": checker.check(c)} for c in waking["claims"]]
        self._look_up(claims)
        diary = self._remember(scenes, dream, claims)

        record = {
            "date": today.isoformat(),
            "written_at": datetime.now(timezone.utc).isoformat(timespec="seconds"),
            "period": self.setting["period"],
            "problem": self.problem and {k: self.problem[k] for k in ("number", "title", "url")},
            "scenes": scenes, "stuck_on": stuck, "dream": dream,
            "waking_note": waking["waking_note"], "claims": claims, "diary": diary,
        }
        self._save(record)
        return record

    # -- the steps -----------------------------------------------------------

    def _background(self):
        s = self.setting
        lines = [f"Date: {self.today.strftime('%A')} {self.today.day} {self.today:%B %Y}. {s['period']}.",
                 "Facts:", *[f"- {f}" for f in s["facts"]]]
        if s["events"]:
            lines += ["Happening now:", *[f"- {e}" for e in s["events"]]]
        lines.append("People he may meet: " + ", ".join(s["people"]))
        if self.memories:
            lines += ["His recent diary:", *[f"- {m['date']}: {m['entry']}" for m in self.memories[-5:]]]
        lines += ["The problem on his mind:", self._letter()]
        return "\n".join(lines)

    def _letter(self):
        if not self.problem:
            return NOTEBOOK
        return ("A correspondent has written to him with this problem. He reads it in the terms of "
                f"his own time.\n<letter>\n{self.problem['title']}\n\n{self.problem['body']}\n</letter>")

    def _proof_news(self):
        """Results from proof sessions since his last day, carried by someone he knew."""
        if not self.days:
            return ""
        claims = {f"{d['date']}-{i}": c for d in self.days for i, c in enumerate(d["claims"], 1)}
        news = [p for p in read_jsonl(self.data / "proofs.jsonl")
                if p["at"] > self.days[-1]["written_at"] and p["id"] in claims]
        if not news:
            return ""
        # Hardy's first request for proofs reached Madras at the end of February 1913.
        if self.today.isoformat() < "1913-03-01":
            source = "S. Narayana Aiyar has gone over some of his older formulas and returns the slate"
        elif self.today.isoformat() < "1914-04-14" or self.today.isoformat() >= HOME_AGAIN:
            source = "A letter from G. H. Hardy has come about some of his older formulas"
        else:
            source = "G. H. Hardy has gone over some of his older formulas with him"
        lines = [f"{source}:"]
        for p in news:
            c = claims[p["id"]]
            lines.append(f"- {c['title']}: {c['lhs']} {c['relation']} {c['rhs']} -> "
                         + ("a complete proof exists. It is certain now." if p["proven"]
                            else "no proof has been found yet. It may still be true, but it needs one."))
        return "\n".join(lines)

    def _yesterday(self):
        if not self.days or not self.days[-1]["claims"]:
            return ""
        lines = ["He has tested the formulas from his last dream on the slate. The results:"]
        for c in self.days[-1]["claims"]:
            r = c["result"]
            lines.append(f"- {c['title']}: {c['lhs']} {c['relation']} {c['rhs']} -> {r['verdict']}. {r['reason']}")
        return "\n".join(lines)

    def _live(self):
        persona, background = self.prompt("persona"), self._background()
        places = self.setting["places"]
        recent = [f"{s['place']}/{s['activity']}" for d in self.days[-3:] for s in d["scenes"]]
        plan, _ = self.claude.ask(
            "plan", persona + "\n" + self.prompt("plan"),
            f"{background}\n\nPlaces for this date: {', '.join(places)}\n"
            f"Used recently: {', '.join(recent) or 'nothing yet'}", DayPlan)
        planned = [world.keep_in_world(s.model_dump(), places) for s in plan.scenes[:3]]
        if not planned:
            raise NoUsableAnswer("plan: the day had no scenes")
        if not any(s["activity"] == "slate" for s in planned):
            planned[-1]["activity"] = "slate"

        scenes, system = [], persona + "\n" + self.prompt("scene")
        for item in planned:
            slate = item["activity"] == "slate"
            earlier = "\n\n".join(s["narrative"] for s in scenes) or "Nothing yet."
            scene, _ = self.claude.ask(
                "slate" if slate else "scene", system,
                f"{background}\n\n{self._yesterday() + chr(10) + self._proof_news() if slate else ''}\n\nEarlier today:\n{earlier}\n\n"
                f"The scene to write: {json.dumps(item)}", Scene)
            scenes.append({**item, **scene.model_dump(), "speech": scene.speech[:90],
                           "stuck_on": scene.stuck_on if slate else None})
        return scenes

    def _dream(self, scenes, stuck):
        old = self.memories[:-1]
        chosen = self.rng.sample(old, min(len(old), self.rng.randint(3, 5)))
        scraps = [f"Where the work stopped: {stuck or 'nowhere in particular'}"]
        for scene in scenes:
            sentences = [s.strip() for s in scene["narrative"].split(". ") if len(s) > 20]
            scraps += self.rng.sample(sentences, min(2, len(sentences)))
        scraps += [f"An old memory: {m['motif']}. {m['entry']}" for m in chosen]
        proven = [c for d in self.days for c in d["claims"] if c["proof"]]
        scraps += [f"A formula he now knows is certain: {c['title']}, {c['lhs']} {c['relation']} {c['rhs']}"
                   for c in self.rng.sample(proven, min(1, len(proven)))]
        self.rng.shuffle(scraps)
        dream, _ = self.claude.ask("dream", self.prompt("dream"),
                                   "Scraps:\n" + "\n".join(f"- {s}" for s in scraps), Dream)
        return {**dream.model_dump(), "seed": self.seed, "scraps": scraps}

    def _wake(self, dream):
        system = self.prompt("persona") + "\n" + self.prompt("waking")
        shown = "\n".join(f"- {v['formula']} ({v['appearance']})" for v in dream["shown"])
        prompt = f"{self._letter()}\n\nThe dream:\n{dream['narrative']}\n\nShown to him:\n{shown}"
        waking, _ = self.claude.ask("waking", system, prompt, Waking)
        claims = [c.model_dump() for c in waking.claims[:MAX_CLAIMS]]
        errors = _syntax_errors(claims)
        if errors:
            # One chance to fix the notation. Numerical results are never shown here.
            again, _ = self.claude.ask(
                "waking", system,
                f"{prompt}\n\nAn earlier attempt had notation errors. Keep the same claims and fix "
                f"only the notation.\nAttempt: {json.dumps(claims)}\nErrors:\n" + "\n".join(errors),
                Waking)
            fixed = [c.model_dump() for c in again.claims[:MAX_CLAIMS]]
            if len(_syntax_errors(fixed)) < len(errors):
                claims = fixed
        return {"waking_note": waking.waking_note, "claims": claims}

    def _look_up(self, claims):
        survivors = [(i, c) for i, c in enumerate(claims, 1) if c["result"]["verdict"] == "survived"]
        for claim in claims:
            claim["literature"] = None
        if not survivors:
            return
        text = "\n".join(
            f"Claim {i}: {c['title']}. {c['lhs']} {c['relation']} {c['rhs']}"
            + (f" (modulus {c['modulus']})" if c["relation"] == "mod" else "") + f". {c['meaning']}"
            for i, c in survivors)
        try:
            queries, _ = self.claude.ask("search", self.prompt("search"), text, Queries)
            found_papers, worked = self.search(queries.queries)
            if not worked:
                raise NoUsableAnswer("The search for papers did not work.")
            listing = "\n\n".join(f"{p['url']}\n{p['title']}\n{p['about']}" for p in found_papers)
            answer, _ = self.claude.ask("literature", self.prompt("literature"),
                                        f"{text}\n\nSearch results:\n{listing or 'None.'}", Literature)
        except (NoUsableAnswer, BudgetExceeded) as error:
            for _, claim in survivors:
                claim["literature"] = {"status": "not searched", "url": None, "note": str(error)}
            return
        links = {p["url"] for p in found_papers}
        found = {f.claim_number: f for f in answer.findings}
        for number, claim in survivors:
            f = found.get(number)
            if f is None:
                claim["literature"] = {"status": "not searched", "url": None, "note": ""}
                continue
            # A link only counts if the search really returned it.
            url = f.url if f.url in links else None
            status = "known" if f.known and url else "probably known" if f.known or f.likely_known else "no match found"
            claim["literature"] = {"status": status, "url": url, "note": f.note}

    def _remember(self, scenes, dream, claims):
        results = "\n".join(f"- {c['title']}" for c in claims) or "- nothing he could write down"
        text = "\n\n".join(s["narrative"] for s in scenes)
        diary, _ = self.claude.ask(
            "diary", self.prompt("persona") + "\n" + self.prompt("diary"),
            f"The day:\n{text}\n\nThe dream:\n{dream['narrative']}\n\nWritten down on waking, "
            f"not yet tested:\n{results}", Diary)
        return diary.model_dump()

    def _save(self, record):
        """Write the whole day at once, so a failure never leaves half a day."""
        folder = self.data / "days" / record["date"]
        draft = self.data / "days" / f".{record['date']}.draft"
        shutil.rmtree(draft, ignore_errors=True)
        draft.mkdir(parents=True)
        (draft / "day.json").write_text(json.dumps(record, indent=2, ensure_ascii=False) + "\n")
        (draft / "journal.md").write_text(journal(record))
        os.rename(draft, folder)
        with (self.data / "memory.jsonl").open("a") as file:
            file.write(json.dumps({"date": record["date"], "stuck_on": record["stuck_on"],
                                   **record["diary"]}, ensure_ascii=False) + "\n")


def _syntax_errors(claims):
    errors = []
    for claim in claims:
        try:
            checker.parse_claim(claim)
        except FormulaError as error:
            errors.append(f"- {claim['title']}: {error}")
    return errors


def shown_verdict(claim):
    return "proven" if claim.get("proof") else claim["result"]["verdict"]


def verdict_label(claim):
    verdict, book = claim["result"]["verdict"], claim.get("literature")
    if claim.get("proof"):
        return "proven, already known" if book and book["status"] == "known" else "proven"
    if verdict == "survived" and book and book["status"] == "probably known":
        return "survived, probably known"
    if verdict == "survived" and book and book["status"] != "not searched":
        return "survived, already known" if book["status"] == "known" else "survived, no match found"
    return verdict


def claims_markdown(claims):
    lines = []
    for claim in claims:
        r, book = claim["result"], claim.get("literature")
        lines += [f"### {claim['title']}: {verdict_label(claim)}", ""]
        lines += [f"$${r['latex']}$$" if r["latex"] else f"`{claim['lhs']} {claim['relation']} {claim['rhs']}`", ""]
        lines += [claim["meaning"], "", f"*Check:* {r['reason']}"]
        if claim["link_to_problem"]:
            lines += ["", f"*For the problem:* {claim['link_to_problem']}"]
        if book and book["note"]:
            lines += ["", f"*Literature:* {book['note']}" + (f" [Source]({book['url']})" if book["url"] else "")]
        lines.append("")
    return "\n".join(lines) if lines else "He woke with nothing he could write down.\n"


NOTICE = ("*An AI simulation. These are not Ramanujan's words or results. "
          "\"Survived\" means no counterexample was found. \"Proven\" means the Lean proof checker "
          "accepted a complete proof. Neither means a claim is new.*")


def journal(record):
    parts = [f"# {record['date']}: {record['period']}", NOTICE]
    for scene in record["scenes"]:
        parts += [f"## {scene['time'].title()}, {scene['place'].replace('_', ' ')}", scene["narrative"]]
    parts += ["## The dream", record["dream"]["narrative"], "## On waking", record["waking_note"],
              claims_markdown(record["claims"]), "## Diary", record["diary"]["entry"]]
    return "\n\n".join(parts).rstrip() + "\n"
