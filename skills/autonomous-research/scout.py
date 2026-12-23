"""Read-only discovery. Emit JSON lines with sample sizes, source pointers and gaps."""
import argparse
import json
import re
import subprocess
import sys
import xml.etree.ElementTree as ET
from datetime import datetime, timezone
from urllib.parse import urlencode

ORG = "the-omega-institute"
BOOKS = f"repos/{ORG}/trureturing-books"
DEFAULTS = ["automata", "computability", "communication complexity", "circuit"]


def get(url, xml=False):
    cmd = (["curl", "-qfsS", "--max-time", "20", url] if url.startswith("https://")
           else ["gh", "api", "--method", "GET", url])
    data = subprocess.run(cmd, check=True, stdout=subprocess.PIPE, timeout=30).stdout
    return ET.fromstring(data) if xml else json.loads(data)


def scan(name, rows, terms=None, **metadata):
    hits = [row for row in rows if not terms or
            any(t.casefold() in row[-1].casefold() for t in terms)]
    print(json.dumps(dict(feed=name, sampled=len(rows), hits=hits, **metadata),
                     ensure_ascii=False))


def problems(status, term="", stems=None):
    query = urlencode(dict(status=status, q=term, limit=50))
    data = get("https://lean4human.org/api/v1/problems?" + query)
    rows = [[p["problemId"], p["status"], p["publishedAt"], p["title"]]
            for p in data["problems"]]
    scan("Lean4Human " + (term or status), rows, stems, nextBefore=data.get("nextBefore"))


def books(terms):
    sha = get(BOOKS + "/commits/HEAD")["sha"]
    tree = get(f"{BOOKS}/git/trees/{sha}?recursive=1")
    paths = [[x["path"]] for x in tree["tree"] if x["path"].endswith(".md")]
    scan("Books", paths, [t.replace(" ", "-") for t in terms], sha=sha,
         truncated=tree["truncated"])


def papers(category):
    query = urlencode(dict(search_query="cat:" + category, sortBy="submittedDate",
                           sortOrder="descending", max_results=10))
    root = get("https://export.arxiv.org/api/query?" + query, xml=True)
    rows = [[entry.findtext("{*}" + key) for key in ("id", "updated", "title")]
            for entry in root.findall("{*}entry")]
    if not rows or any("arxiv.org/api/errors" in row[0] for row in rows):
        raise ValueError("empty or invalid arXiv result")
    scan(category, rows)


def threads(query, terms):
    params = urlencode(dict(q=query, sort="updated", order="desc", per_page=100))
    data = get("search/issues?" + params)
    rows, handoffs = [], []
    for x in data["items"]:
        body = x["body"] or ""
        url = x["html_url"]
        if f"/{ORG}/trureturing-requests/issues/" in url:
            for source in sorted(set(re.findall(
                    rf"https://github\.com/{ORG}/trureturing-research/issues/\d+", body))):
                handoffs.append([source, url, x["state"]])
        # "turing" occurs in every trureturing link. Keep broad stems for titles
        # and Lean4Human repository names, use specific phrases in prose.
        title = x["title"]
        if "/lean4human/" in url:
            title += " " + url
        prose = re.sub(r"https?://\S+|trureturing", " ", body, flags=re.I)
        match = next((term for term in terms if term.casefold() in title.casefold()), None)
        if not match:
            match = next((term for term in terms
                          if term not in {"comput", "automat"}
                          and term.casefold() in prose.casefold()), None)
        if match:
            rows.append([url, x["updated_at"], x["state"], match, x["title"]])
    print(json.dumps(dict(feed=query, sampled=len(data["items"]), hits=rows,
                          handoffs=handoffs, total=data["total_count"],
                          incomplete=data["incomplete_results"]), ensure_ascii=False))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--term", action="append")
    args = parser.parse_args()
    terms = args.term or DEFAULTS
    stems = terms if args.term else terms + ["comput", "automat", "turing", "period set",
                                            "complexity", "algorithm", "rule 110", "half-duplex",
                                            "sorting", "cellular automaton", "finite-state"]
    print(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(), terms=terms)))
    feeds = [(problems, (s, "", stems)) for s in ("proved", "disproved")]
    feeds += [(problems, ("all", t)) for t in terms]
    feeds += [(books, (stems,)), (threads, ("org:lean4human is:public comments:>0", stems))]
    feeds += [(threads, (f"repo:{ORG}/trureturing-{repo} is:issue", stems))
              for repo in ("research", "requests")]
    feeds += [(papers, (c,)) for c in ("cs.CC", "cs.FL", "cs.LO", "cs.DS")]
    failed = False
    for fn, params in feeds:
        try:
            fn(*params)
        except (OSError, subprocess.SubprocessError, ValueError, KeyError, ET.ParseError) as err:
            print(json.dumps(dict(failed=fn.__name__, args=params, error=str(err))))
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
