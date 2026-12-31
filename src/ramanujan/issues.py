"""Problems come in as GitHub issues, and results go back as comments."""

import json
import subprocess

from .pipeline import NOTICE, claims_markdown

ENDING = "The simulation has reached its end"


def gh(*args, body=None):
    done = subprocess.run(["gh", *args], input=body, capture_output=True, text=True, check=True)
    return done.stdout


def choose_problem(issues, owner):
    """The oldest open issue written by the owner. Everyone else is ignored."""
    mine = [i for i in issues if i["author"]["login"].lower() == owner.lower()]
    if not mine:
        return None
    oldest = min(mine, key=lambda i: i["number"])
    return {"number": oldest["number"], "title": oldest["title"], "url": oldest["url"],
            "body": oldest["body"][:6000]}


def fetch_problem(config):
    found = gh("issue", "list", "--repo", config["repo"], "--label", "problem", "--state", "open",
               "--author", config["owner"], "--limit", "100", "--json", "number,title,body,url,author")
    return choose_problem(json.loads(found), config["owner"])


def comment_text(record):
    text = (f"## The night of {record['date']}\n\n{record['dream']['narrative']}\n\n"
            f"{claims_markdown(record['claims'])}\n---\n{NOTICE}")
    return text.replace("@", "@\u200b")  # never notify a stranger by accident


def post_comment(config, record):
    if record["problem"]:
        gh("issue", "comment", str(record["problem"]["number"]), "--repo", config["repo"],
           "--body-file", "-", body=comment_text(record))


def post_proof(config, claim, problem, entry):
    """Tell the issue about a new proof."""
    formula = f"$${claim['result']['latex']}$$" if claim["result"]["latex"] else claim["title"]
    link = f"https://github.com/{config['repo']}/blob/main/{entry['file']}"
    text = (f"## Proven: {claim['title']}\n\n{formula}\n\nThe Lean proof checker accepted a complete proof "
            f"of this formula. [Read the proof]({link})\n\nProven means true. It does not mean the formula "
            f"is new, or that the whole problem is solved.\n\n---\n{NOTICE}")
    gh("issue", "comment", str(problem["number"]), "--repo", config["repo"], "--body-file", "-",
       body=text.replace("@", "@\u200b"))


def announce_end(config):
    found = json.loads(gh("issue", "list", "--repo", config["repo"], "--state", "all",
                          "--search", f'"{ENDING}" in:title', "--json", "title"))
    if not any(i["title"].startswith(ENDING) for i in found):
        gh("issue", "create", "--repo", config["repo"], "--title", ENDING, "--body-file", "-",
           body="The clock has reached the end of the story, so no more days will be simulated. "
                "What should happen next? To start again, change the dates in config.yaml. "
                "Otherwise, disable the daily workflow.")
