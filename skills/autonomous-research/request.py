"""Preview a reviewed formalization request on stdin or file it once with --publish."""
import argparse
import json
import re
import subprocess
import sys
from itertools import chain

ORG = "the-omega-institute"
RESEARCH = f"{ORG}/trureturing-research"
REQUESTS = f"{ORG}/trureturing-requests"
SOURCE = rf"https://github\.com/{RESEARCH}/issues/([1-9]\d*)(?:#issuecomment-([1-9]\d*))?"


def gh(*args, body=None):
    return subprocess.run(["gh", *args], input=body, text=True, check=True,
                          stdout=subprocess.PIPE).stdout.strip()


def existing(number, source, title, distinct_from):
    # Also read recent issues directly because the search index can lag a write.
    query = f'repo:{REQUESTS} is:issue in:body "trureturing-research/issues/{number}"'
    hits = json.loads(gh("api", "-X", "GET", "search/issues", "-f", f"q={query}",
                         "-F", "per_page=100"))
    if hits["incomplete_results"] or hits["total_count"] != len(hits["items"]):
        raise SystemExit("Incomplete duplicate search. Inspect related requests manually.")
    recent = json.loads(gh("api", f"repos/{REQUESTS}/issues?state=all&per_page=100"))
    related, cited = {}, {}
    for item in recent + hits["items"]:
        if "pull_request" in item:
            continue
        if item["title"].casefold() == title.casefold():
            return item["html_url"]
        body = item["body"] or ""
        # A later request can cite this proof as prior work. Finish checking
        # titles before falling back to a citation, even on a retry.
        if re.search(re.escape(source) + r"(?![\d#])", body):
            cited[item["number"]] = item["html_url"]
        elif any(n == number for n, _ in re.findall(SOURCE, body)):
            if item["number"] not in distinct_from:
                related[item["number"]] = item["html_url"]
    if len(cited) == 1:
        return next(iter(cited.values()))
    related.update(cited)
    if related:
        raise SystemExit("Compare other targets from this thread before filing.\n" +
                         "\n".join(related.values()))


def link_back(number, url):
    """Reconcile the whole Research thread before writing, including on retry."""
    path = f"repos/{RESEARCH}/issues/{number}"
    thread = json.loads(gh("api", path))
    pages = json.loads(gh("api", f"{path}/comments?per_page=100", "--paginate", "--slurp"))
    for item in chain([thread], *pages):
        if re.search(re.escape(url) + r"(?!\d)", item["body"] or ""):
            return item["html_url"]

    body = f"The formalization request and acceptance criteria are in {url}."
    written = gh("issue", "comment", thread["html_url"], "--body-file", "-", body=body)
    match = re.fullmatch(re.escape(thread["html_url"]) + r"#issuecomment-(\d+)", written)
    if not match:
        raise SystemExit("Unclear backlink. Inspect the Research thread before retrying.")
    comment = json.loads(gh("api", f"repos/{RESEARCH}/issues/comments/{match[1]}"))
    if comment["html_url"] != written or comment["body"].strip() != body:
        raise SystemExit("Backlink readback differed. Inspect the Research thread.")
    return written


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("source", help="Research issue or proof comment permalink")
    parser.add_argument("title")
    parser.add_argument("--publish", action="store_true")
    parser.add_argument("--link-back", action="store_true",
                        help="With --publish, link the verified request from Research once")
    parser.add_argument("--distinct-from", type=int, action="append", default=[],
                        help="Reviewed different target in the same thread (Requests number)")
    args = parser.parse_args()
    match = re.fullmatch(SOURCE, args.source)
    body = sys.stdin.read().strip()
    title = args.title.strip()
    if not match or not title or not re.search(re.escape(args.source) + r"(?![\d#])", body):
        parser.error("Supply a title and include the exact Research permalink in the body.")
    if not args.publish:
        print(title, body, sep="\n\n")
        return

    number, comment = match.groups()
    path = f"comments/{comment}" if comment else number
    proof = json.loads(gh("api", f"repos/{RESEARCH}/issues/{path}"))
    if proof["html_url"] != args.source or "pull_request" in proof:
        parser.error("Research source mismatch.")
    url = existing(number, args.source, title, args.distinct_from)
    if not url:
        url = gh("issue", "create", "-R", REQUESTS, "--title", title,
                 "--body-file", "-", body=body)
    if not re.fullmatch(rf"https://github\.com/{REQUESTS}/issues/[1-9]\d*", url):
        raise SystemExit("Unclear issue URL. Reconcile on GitHub before retrying.")
    print(url, flush=True)
    issue = json.loads(gh("issue", "view", url, "--json", "url,state,title,body"))
    if (issue["url"] != url or issue["title"] != title or
            issue["body"].replace("\r\n", "\n").strip() != body):
        raise SystemExit("Review the linked request and compare its statement before continuing.")
    print(issue["state"], issue["title"])
    if args.link_back:
        print("Research", link_back(number, url))


if __name__ == "__main__":
    main()
