"""Searches two free databases of research papers that welcome programs.

GitHub's built-in sign-in does not include Copilot's web search, so the search
is done here and the results are handed to Claude to judge.
"""

import json
import re
import time
import urllib.parse
import urllib.request
import xml.etree.ElementTree as xml

AGENT = {"User-Agent": "literature-check/1.0"}
ATOM = "{http://www.w3.org/2005/Atom}"


def _get(url):
    with urllib.request.urlopen(urllib.request.Request(url, headers=AGENT), timeout=30) as reply:
        return reply.read(5_000_000)


def _arxiv(words, get):
    query = " AND ".join(f"all:{w}" for w in words[:6])
    url = "https://export.arxiv.org/api/query?" + urllib.parse.urlencode({"search_query": query, "max_results": 6})
    for entry in xml.fromstring(get(url)).iter(f"{ATOM}entry"):
        link = (entry.findtext(f"{ATOM}id") or "").replace("http://", "https://")
        yield {"url": link, "title": entry.findtext(f"{ATOM}title") or "", "about": entry.findtext(f"{ATOM}summary") or ""}


def _openalex(words, get):
    fields = "id,doi,title,publication_year,abstract_inverted_index"
    url = "https://api.openalex.org/works?" + urllib.parse.urlencode(
        {"search": " ".join(words), "per-page": 6, "select": fields})
    for work in json.loads(get(url))["results"]:
        places = [(i, w) for w, spots in (work.get("abstract_inverted_index") or {}).items() for i in spots]
        yield {"url": work.get("doi") or work["id"], "title": work.get("title") or "",
               "about": " ".join(w for _, w in sorted(places))}


def search(queries, get=_get, wait=3):
    """Returns (papers, whether at least one search worked)."""
    found, worked = {}, False
    for query in queries[:6]:
        words = re.findall(r"[A-Za-z][A-Za-z0-9-]+", query)[:10]
        if not words:
            continue
        for source in (_arxiv, _openalex):
            try:
                for paper in source(words, get):
                    if paper["url"].startswith("https://"):
                        found.setdefault(paper["url"], {k: " ".join(v.split())[:900] for k, v in paper.items()})
                worked = True
            except (OSError, ValueError, KeyError, xml.ParseError):
                continue
        time.sleep(wait)  # arXiv asks programs to leave three seconds between searches
    return list(found.values()), worked
