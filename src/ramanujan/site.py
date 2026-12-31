"""Builds the static web page. All text from Claude is escaped here."""

import json
import shutil
from datetime import date
from html import escape
from pathlib import Path
from string import Template

import yaml

from .llm import read_jsonl
from .pipeline import HOME_AGAIN, load_days, shown_verdict, verdict_label

VERDICTS = ("proven", "survived", "inconclusive", "refuted", "trivial")


def build(root, data, config, out):
    root, data, out = Path(root), Path(data), Path(out)
    days = load_days(data)
    for claim in (c for d in days for c in d["claims"] if c["proof"]):
        claim["proof"]["url"] = f"https://github.com/{config['repo']}/blob/main/{claim['proof']['file']}"
    template = Template((root / "web" / "template.html").read_text())
    shutil.rmtree(out, ignore_errors=True)
    (out / "days").mkdir(parents=True)
    for name in ("style.css", "world.js"):
        shutil.copy(root / "web" / name, out / name)
    (out / ".nojekyll").touch()

    def page(path, title, day, body, base):
        (out / path).write_text(template.substitute(
            title=escape(title), base=base, repo=escape(config["repo"]), day_json=_day_json(day),
            caption=escape(_long_date(day["date"]) if day else "Before the first day"), body=body))

    latest = days[-1] if days else None
    front = [_donate(data, config, len(days))]
    front.append(_day(latest) if latest else
                 '<section class="empty"><h1>He has not dreamed yet</h1>'
                 "<p>His first day will appear here after the first run.</p></section>")
    front += [_claims_table(days), _archive(days, str(config.get("start_date", "")))]
    page("index.html", "Ramanujan Dreams", latest, "\n".join(front), "")
    for i, day in enumerate(days):
        body = _day(day) + _neighbours(days, i)
        page(f"days/{day['date']}.html", f"{_long_date(day['date'])} - Ramanujan Dreams", day, body, "../")
    return out / "index.html"


def _long_date(text):
    d = date.fromisoformat(text)
    return f"{d.day} {d:%B %Y}"


def _day_json(day):
    """Only what the animation needs, safe to place inside a script element."""
    if day is None:
        return "null"
    slim = {
        "date": _long_date(day["date"]),
        "abroad": "1914-03-17" <= day["date"] < HOME_AGAIN,
        "scenes": [{k: s[k] for k in ("place", "time", "weather", "activity", "speech")} for s in day["scenes"]],
        "claims": [{"latex": c["result"]["latex"], "title": c["title"], "verdict": shown_verdict(c)}
                   for c in day["claims"]],
    }
    return json.dumps(slim).replace("<", "\\u003c").replace("&", "\\u0026")


def _paragraphs(text):
    return "".join(f"<p>{escape(p.strip())}</p>" for p in text.split("\n") if p.strip())


def _formula(claim):
    plain = escape(f"{claim['lhs']} {claim['relation']} {claim['rhs']}"
                   + (f" ({claim['modulus']})" if claim["relation"] == "mod" else ""))
    tex = claim["result"]["latex"]
    return f'<div class="formula" data-tex="{escape(tex)}"><code>{plain}</code></div>'


def _mark(claim):
    return f'<span class="mark {shown_verdict(claim)}">{escape(verdict_label(claim))}</span>'


def _claim(claim):
    parts = [f'<article class="claim"><h3>{escape(claim["title"])}</h3>{_mark(claim)}', _formula(claim),
             f'<p>{escape(claim["meaning"])}</p>', f'<p class="check">{escape(claim["result"]["reason"])}']
    example = claim["result"]["counterexample"]
    if example:
        parts.append(f" Left side: {escape(example['left'])}. Right side: {escape(example['right'])}.")
    parts.append("</p>")
    if claim.get("proof"):
        parts.append(f'<p><b>Proof:</b> The Lean proof checker accepted a complete proof. '
                     f'<a href="{escape(claim["proof"]["url"])}">Read it</a></p>')
    if claim["link_to_problem"]:
        parts.append(f'<p><b>For the problem:</b> {escape(claim["link_to_problem"])}</p>')
    book = claim.get("literature")
    if book and book["note"]:
        link = f' <a href="{escape(book["url"])}" rel="nofollow noopener">Source</a>' if book["url"] else ""
        parts.append(f'<p><b>Literature:</b> {escape(book["note"])}{link}</p>')
    return "".join(parts) + "</article>"


def _day(day):
    problem = day["problem"]
    letter = (f'<p class="letter">Problem: <a href="{escape(problem["url"])}">{escape(problem["title"])}</a></p>'
              if problem else '<p class="letter">No letter today. He followed his own notebook.</p>')
    claims = "".join(_claim(c) for c in day["claims"]) or "<p>He woke with nothing he could write down.</p>"
    scenes = "".join(f"<h3>{escape(s['time'].title())}, {escape(PLACES.get(s['place'], s['place']))}</h3>"
                     + _paragraphs(s["narrative"]) for s in day["scenes"])
    return f"""<section class="day">
<h1>{_long_date(day['date'])}</h1>
<p class="period">{escape(day['period'])}</p>{letter}
<div class="columns"><div class="dream"><h2>The dream</h2>{_paragraphs(day['dream']['narrative'])}
<h2>On waking</h2>{_paragraphs(day['waking_note'])}</div>
<div class="claims"><h2>What he wrote down</h2>{claims}</div></div>
<details class="journal"><summary>Read the whole day</summary>{scenes}<h3>Diary</h3>{_paragraphs(day['diary']['entry'])}</details>
</section>"""


PLACES = {"home_madras": "at home in Madras", "temple": "at the temple", "port_office": "at the port office",
          "beach": "by the sea", "ship": "aboard ship", "cambridge_room": "in his room in Cambridge",
          "trinity_court": "in the Trinity court"}


def _donate(data, config, day_count):
    url = config.get("kofi_url") or ""
    if not url.startswith("https://ko-fi.com/"):
        return ""
    funding = yaml.safe_load((data / "funding.yaml").read_text()) if (data / "funding.yaml").exists() else {}
    raised, updated = float(funding.get("raised_usd") or 0), funding.get("updated")
    spent = sum(e["usd"] for e in read_jsonl(data / "costs.jsonl"))
    facts = []
    if day_count and spent:
        average = spent / day_count
        facts += [("One day costs about", f"${average:.2f}"), ("Spent so far", f"${spent:.2f}")]
    facts.append(("Raised so far", f"${raised:.2f}"))
    if day_count and spent:
        facts.append(("Days paid for", str(int(raised / average))))
    rows = "".join(f"<div><dt>{k}</dt><dd>{v}</dd></div>" for k, v in facts)
    when = f" Donation total last updated {escape(str(updated))}." if updated else ""
    return f"""<aside class="donate">
<a class="button" href="{escape(url)}" rel="noopener">Fund his next day</a><dl>{rows}</dl>
<p>Donations help pay for running the simulation. They don't start a run or buy a result.{when}</p></aside>"""


def _claims_table(days):
    rows = []
    for day in reversed(days):
        for c in day["claims"]:
            rows.append(f'<tr data-verdict="{shown_verdict(c)}"><td><a href="days/{day["date"]}.html">'
                        f'{_long_date(day["date"])}</a></td><td>{escape(c["title"])}{_formula(c)}</td>'
                        f"<td>{_mark(c)}</td></tr>")
    if not rows:
        return ""
    buttons = "".join(f'<button type="button" data-filter="{v}" aria-pressed="false">{v.title()}</button>'
                      for v in VERDICTS)
    return f"""<section class="all"><h2>Every formula so far</h2>
<div class="filters"><button type="button" data-filter="" aria-pressed="true">All {len(rows)}</button>{buttons}</div>
<div class="scroll"><table><thead><tr><th>Night</th><th>Formula</th><th>Verdict</th></tr></thead>
<tbody>{''.join(rows)}</tbody></table></div></section>"""


def _archive(days, start):
    """This story's days, then any from an earlier run under their own heading."""
    if len(days) < 2:
        return ""
    item = lambda d: (f'<li><a href="days/{d["date"]}.html">{_long_date(d["date"])}</a> '
                      f'{escape(d["diary"]["motif"])}</li>')
    now = [d for d in reversed(days) if d["date"] >= start]
    before = [d for d in reversed(days) if d["date"] < start]
    html = '<section class="archive">'
    if now:
        html += f"<h2>Past days</h2><ul>{''.join(map(item, now))}</ul>"
    if before:
        html += (f"<h2>An earlier run, set in {before[-1]['date'][:4]}</h2>"
                 f"<p>He began at the Madras Port Trust and knew only his early work.</p>"
                 f"<ul>{''.join(map(item, before))}</ul>")
    return html + "</section>"



def _neighbours(days, i):
    links = []
    if i > 0:
        links.append(f'<a href="{days[i - 1]["date"]}.html">Previous day</a>')
    if i + 1 < len(days):
        links.append(f'<a href="{days[i + 1]["date"]}.html">Next day</a>')
    return f'<nav class="neighbours">{" ".join(links)}</nav>'
