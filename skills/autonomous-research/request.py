"""Preview a reviewed formalization request on stdin or file it once with --publish."""
import argparse
import json
import re
import subprocess
import sys
from itertools import chain
from pathlib import Path

from scout import receipt_text, thread_items

ORG = "the-omega-institute"
RESEARCH = f"{ORG}/trureturing-research"
REQUESTS = f"{ORG}/trureturing-requests"
SOURCE = rf"https://github\.com/{RESEARCH}/issues/([1-9]\d*)(?:#issuecomment-([1-9]\d*))?"
PROOF_URL = "{{proof_url}}"


def gh(*args, body=None):
    return subprocess.run(["gh", *args], input=body, text=True, check=True,
                          stdout=subprocess.PIPE).stdout.strip()


def opening(title, body):
    """Recover a previous run even before GitHub search indexes a new proof."""
    pages = json.loads(gh("api", f"repos/{RESEARCH}/issues?state=all&per_page=100",
                          "--paginate", "--slurp"))
    matches = [item["html_url"] for item in chain.from_iterable(pages)
               if "pull_request" not in item and item["title"].casefold() == title.casefold()]
    if len(matches) > 1:
        raise SystemExit("Compare the matching Research issues before filing.\n" +
                         "\n".join(matches))
    url = matches[0] if matches else gh("issue", "create", "-R", RESEARCH,
                                       "--title", title, "--body-file", "-", body=body)
    match = re.fullmatch(SOURCE, url)
    if not match or match[2]:
        raise SystemExit("Unclear Research issue URL. Reconcile on GitHub before retrying.")
    print("Proof", url, file=sys.stderr, flush=True)
    return url


def existing(number, source, title, distinct_from):
    try:
        _, comments, _, found = thread_items(number)
    except (OSError, subprocess.SubprocessError, ValueError, KeyError) as err:
        raise SystemExit(f"Could not check existing requests. {err}") from err
    receipts = {(c["body"] or "").strip() for c in comments.values()}
    related, cited = {}, {}
    for item in found.values():
        if "pull_request" in item:
            continue
        if item["title"].casefold() == title.casefold():
            return item["html_url"]
        body = item["body"] or ""
        # A later request can cite this proof as prior work. Finish checking
        # titles before falling back to a citation, even on a retry.
        if re.search(re.escape(source) + r"(?![\d#])", body):
            cited[item["number"]] = item["html_url"]
        elif (any(n == number for n, _ in re.findall(SOURCE, body)) or
              receipt_text(item["html_url"]) in receipts):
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

    body = receipt_text(url)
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
    parser.add_argument("source", help="Research permalink or, with --new-proof, issue title")
    parser.add_argument("title")
    parser.add_argument("--new-proof", type=Path, metavar="FILE",
                        help="Also publish a reviewed Research opening. Put {{proof_url}} "
                             "in the request on stdin.")
    parser.add_argument("--publish", action="store_true")
    parser.add_argument("--link-back", action="store_true",
                        help="With --publish, link the verified request from Research once")
    parser.add_argument("--distinct-from", type=int, action="append", default=[],
                        help="Reviewed different target in the same thread (Requests number)")
    args = parser.parse_args()
    body = sys.stdin.read().replace("\r\n", "\n").strip()
    title = args.title.strip()
    if args.new_proof:
        research_title = args.source.strip()
        proof_body = args.new_proof.read_text(encoding="utf-8").strip()
        if (not research_title or not title or not proof_body or
                not re.search(re.escape(PROOF_URL) + r"(?![\w/#])", body) or
                re.fullmatch(SOURCE, research_title) or args.distinct_from):
            parser.error("Supply two titles, a proof and a request citing {{proof_url}}. "
                         "Use a permalink for an existing thread.")
        if not args.publish:
            print(research_title, proof_body, title, body, sep="\n\n")
            return
        args.source = opening(research_title, proof_body)
        body = body.replace(PROOF_URL, args.source)
    match = re.fullmatch(SOURCE, args.source)
    if not match or not title or not re.search(re.escape(args.source) + r"(?![\w/#])", body):
        parser.error("Supply a title and include the exact Research permalink in the body.")
    if not args.publish:
        print(title, body, sep="\n\n")
        return

    number, comment = match.groups()
    path = f"comments/{comment}" if comment else number
    proof = json.loads(gh("api", f"repos/{RESEARCH}/issues/{path}"))
    if proof["html_url"] != args.source or "pull_request" in proof:
        parser.error("Research source mismatch.")
    if args.new_proof and (proof["title"] != research_title or
                           (proof["body"] or "").replace("\r\n", "\n").strip() != proof_body):
        raise SystemExit("Research title or proof differs. Review it before filing.")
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
