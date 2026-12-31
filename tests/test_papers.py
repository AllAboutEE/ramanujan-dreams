import json

import pytest

from ramanujan import papers
from ramanujan.models import Finding, Literature, Queries
from ramanujan.pipeline import Day, verdict_label
from test_checker import claim

ATOM = b"""<feed xmlns="http://www.w3.org/2005/Atom"><entry><id>http://arxiv.org/abs/1</id>
<title>A  title</title><summary>About</summary></entry></feed>"""
ALEX = json.dumps({"results": [{"id": "https://openalex.org/W1", "doi": None, "title": "B",
                                "abstract_inverted_index": {"sums": [1], "Odd": [0]}}]}).encode()


def test_both_databases_are_read():
    found, worked = papers.search(["catalan series"], lambda url: ATOM if "arxiv" in url else ALEX, wait=0)
    assert worked and found == [{"url": "https://arxiv.org/abs/1", "title": "A title", "about": "About"},
                                {"url": "https://openalex.org/W1", "title": "B", "about": "Odd sums"}]


def test_one_or_both_databases_can_fail():
    def broken(url):
        if "arxiv" in url:
            raise OSError
        return ALEX
    assert len(papers.search(["catalan"], broken, wait=0)[0]) == 1
    assert papers.search(["catalan"], lambda url: b"nonsense", wait=0) == ([], False)


class Librarian:
    def __init__(self, **finding):
        self.finding = {"claim_number": 1, "known": False, "likely_known": False, "url": None, "note": "n"} | finding

    def ask(self, step, system, prompt, shape):
        return (Queries(queries=["q"]) if shape is Queries else Literature(findings=[Finding(**self.finding)])), []


@pytest.mark.parametrize("finding, worked, status", [
    ({"known": True, "url": "https://a"}, True, "known"),
    ({"known": True, "url": "https://invented"}, True, "probably known"),
    ({"likely_known": True}, True, "probably known"),
    ({}, True, "no match found"),
    ({}, False, "not searched"),
])
def test_labels_never_claim_more_than_the_search_showed(tmp_path, finding, worked, status):
    item = {**claim("pi", ">", "3"), "title": "t", "meaning": "m", "result": {"verdict": "survived"}}
    listing = [{"url": "https://a", "title": "t", "about": "x"}]
    Day(".", tmp_path, {}, Librarian(**finding), search=lambda q: (listing if worked else [], worked))._look_up([item])
    assert item["literature"]["status"] == status
    assert item["literature"]["url"] in (None, "https://a")
    assert verdict_label(item) == {"known": "survived, already known", "probably known": "survived, probably known",
                                   "no match found": "survived, no match found", "not searched": "survived"}[status]
