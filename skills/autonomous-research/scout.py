"""Read-only discovery. Emit JSON lines with sample sizes, source pointers and gaps."""
import argparse
import hashlib
import io
import json
import os
import re
import subprocess
import sys
import tarfile
import threading
import time
import xml.etree.ElementTree as ET
import zlib
from collections import Counter
from datetime import datetime, timezone
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urlencode

ORG = "the-omega-institute"
BOOKS = f"repos/{ORG}/trureturing-books"
DEFAULTS = ["automata", "computability", "communication complexity", "circuit", "NP-complete"]
SUBJECTS = ("computational-complexity", "computability-theory", "algorithms",
            "automata-theory", "cellular-automata", "theoretical-computer-science")
NUMBERS = dict(zip("zero one two three four five six seven eight nine ten".split(),
                   map(str, range(11))))


def words(text):
    text = re.sub(r"([A-Z]+)([A-Z][a-z])", r"\1 \2", text)
    text = re.sub(r"([a-z])([A-Z])", r"\1 \2", text)
    return {NUMBERS.get(w, w) for w in re.findall(r"[a-z]+|\d+", text.casefold())}


def topic_directories(paths, terms):
    """Find whole directory names without broadening the filename ranking."""
    def key(name):
        return re.sub(r"[\s_-]+", "", name.casefold())

    names = {key(t) for t in terms if any(c.isalpha() for c in t)}
    names.update({t + "s" for t in names if len(t) > 2 and t[-1].isalpha()})
    groups = {}
    for path in paths:
        parts = path.split("/")
        for i, part in enumerate(parts[1:-1], 1):
            if i == 1 and parts[0] == "D5" and re.fullmatch(r"S\d+", part):
                continue
            if key(part) in names:
                folder = "/".join(parts[:i + 1])
                group = groups.setdefault(folder, dict(path=folder, files=0, example=path))
                group["files"] += 1
    return [groups[p] for p in sorted(groups)]


def card_sources(git, revision, hits):
    """Expose related papers even when the card itself treats another theorem."""
    sources, unread = {}, []
    paths = [path for path, _ in hits if "\n" not in path]
    unread.extend(path for path, _ in hits if "\n" in path)
    result = dict(cardSources=sources, unreadCards=unread)
    if not paths:
        return result
    queries = "".join(f"{revision}:{path}\n" for path in paths).encode()
    try:
        blobs = io.BytesIO(git("cat-file", "--batch", input=queries, text=False))
        for path in paths:
            header = blobs.readline().split()
            if header[-1:] == [b"missing"]:
                unread.append(path)
                continue
            if len(header) != 3 or header[1] != b"blob":
                raise ValueError("Unexpected card object")
            body = blobs.read(int(header[2]))
            if blobs.read(1) != b"\n":
                raise ValueError("Incomplete card data")
            card = body.decode("utf-8", errors="replace")
            title = re.search(r"^# (.+)$", card, re.M)
            sources[path] = dict(title=title[1].strip() if title else None,
                                 citedPapers=sorted(set(ARXIV.findall(card))))
    except (OSError, subprocess.SubprocessError, ValueError) as err:
        unread.extend(p for p in paths if p not in sources and p not in unread)
        result["cardReadError"] = str(err)
    return result


def library(root, terms):
    """Rank tracked filenames, then read the matching cards at the same revision."""
    def git(*args, text=True, input=None):
        return subprocess.check_output(["git", "-C", root, *args], text=text, input=input,
                                       env={**os.environ, "GIT_NO_LAZY_FETCH": "1",
                                            "GIT_OPTIONAL_LOCKS": "0"})

    revision = git("rev-parse", "HEAD").strip()
    aliases = [words(term) for term in terms]
    wanted = set().union(*aliases)
    # A digit in 2RFA or BaseFour helps rank a match but is weak evidence
    # on its own. Keep standalone number searches and identifiers like A057.
    required = set()
    for alias in aliases:
        names = {w for w in alias if w.isalpha() and len(w) > 1}
        required.update(names or alias)
    if not wanted:
        raise SystemExit("Supply a searchable name or number with --term.")
    for directory, suffix in (("D5", ".lean"), ("Problems", ".md")):
        paths = git("ls-tree", "-rz", "--name-only", revision, "--", directory).split("\0")
        paths = [p for p in paths if p.endswith(suffix)]
        if not paths:
            raise SystemExit(f"No tracked {directory} files at {revision}. Check --library.")
        hits = []
        for path in paths:
            overlap = wanted & words(Path(path).stem)
            if overlap & required:
                hits.append([path, sorted(overlap)])
        hits.sort(key=lambda row: (-len(row[1]), row[0]))
        groups = topic_directories(paths, terms)
        cards = card_sources(git, revision, hits[:30]) if directory == "Problems" else {}
        scan(directory, hits[:30], sha=revision, query=sorted(wanted), matchAny=sorted(required),
             topicDirectories=groups[:30], directoriesMatched=len(groups),
             indexed=len(paths), matched=len(hits), truncated=len(hits) > 30, **cards)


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


PROOF_ROLES = {"prior-solution", "written-proof"}


def proof_sources(pid):
    if not L4H.fullmatch(pid):
        raise ValueError("Invalid problem ID")
    item = get("https://lean4human.org/api/v1/problems/" + pid)
    if item["problemId"] != pid or item["status"] != "unproved":
        raise ValueError("Problem ID or status changed")
    refs = [dict(role=r["role"], url=r["url"], locator=r.get("locator"))
            for r in item["references"] if r.get("role") in PROOF_ROLES]
    if not refs or not all(r["url"] for r in refs):
        raise ValueError("Missing proof reference or URL")
    return refs


def problems(status, term="", stems=None, subject="", *, seen, origins=None):
    selector = dict(subject=subject) if subject else dict(q=term)
    query = urlencode(dict(status=status, limit=50, **selector))
    data = get("https://lean4human.org/api/v1/problems?" + query)
    rows, literature, errors = [], {}, {}
    for p in data["problems"]:
        pid, title = p["problemId"], p["title"]
        if stems and not any(t.casefold() in title.casefold() for t in stems):
            continue
        # Supplement the original feeds without suppressing a record that
        # was sampled but filtered out by the title scan.
        if pid in literature or (subject and pid in seen):
            continue
        rows.append([pid, p["status"], p["publishedAt"], title])
        # Keep formal status separate from what the cited source knew at its date.
        source = p.get("literature") or {}
        literature[pid] = {k: source[k] for k in ("roles", "openAsOf", "originalAuthors")
                           if k in source}
        if (pid not in seen and p["status"] == "unproved"
                and PROOF_ROLES.intersection(source.get("roles") or [])):
            try:
                literature[pid]["proofSources"] = proof_sources(pid)
            except (OSError, subprocess.SubprocessError, ValueError, KeyError,
                    TypeError, AttributeError) as err:
                errors[pid] = str(err)
        if (origins is not None and pid not in seen and p["status"] in ("proved", "disproved")
                and source.get("openAsOf")):
            # A keyword hit can suppress a later subject row or have no matching
            # subject feed at all. Group these hits by their primary subject.
            keys = p.get("subjectKeys") or []
            group = subject or (keys[0] if keys else term or status)
            origins.setdefault(group, []).append(pid)
    seen.update(literature)
    label = "subject " + subject if subject else term or status
    print(json.dumps(dict(feed="Lean4Human " + label, sampled=len(data["problems"]),
                          hits=rows, literature=literature, errors=errors,
                          nextBefore=data.get("nextBefore")),
                     ensure_ascii=False))
    return bool(errors)


def archive_books(sha, files, terms, truncated, reason):
    """Read one pinned archive without unpacking it or trusting path names alone."""
    pending = {p: blob for p, blob in files.items() if p.startswith("books/")}
    expected = len(pending)
    hits = {term: [] for term in terms}
    cmd = ["gh", "api", f"{BOOKS}/tarball/{sha}"]
    with subprocess.Popen(cmd, stdout=subprocess.PIPE) as proc:
        timeout = threading.Timer(180, proc.kill)
        timeout.start()
        try:
            with tarfile.open(fileobj=proc.stdout, mode="r|gz") as archive:
                for member in archive:
                    path = member.name.partition("/")[2]
                    if path not in pending or not member.isfile():
                        continue
                    raw = archive.extractfile(member).read()
                    header = f"blob {len(raw)}\0".encode()
                    if hashlib.sha1(header + raw).hexdigest() != pending[path]:
                        continue
                    text = raw.decode("utf-8").casefold()
                    del pending[path]
                    for term in hits:
                        if term.casefold() in text:
                            hits[term].append([path])
            # Drain any trailing archive padding before checking gh's exit status.
            while proc.stdout.read(65536):
                pass
            if proc.wait():
                raise subprocess.CalledProcessError(proc.returncode, cmd)
        finally:
            timeout.cancel()
            if proc.poll() is None:
                proc.kill()
    incomplete = truncated or bool(pending)
    for term, paths in hits.items():
        scan("Books text " + term, sorted(paths)[:30], sha=sha, source="archive",
             searchError=reason, verifiedFiles=expected - len(pending),
             matched=len(paths), unverified=len(pending), missing=sorted(pending)[:10],
             incomplete=incomplete, truncated=incomplete or len(paths) > 30)
    return incomplete


def books(stems, terms):
    sha = get(BOOKS + "/commits/HEAD")["sha"]
    tree = get(f"{BOOKS}/git/trees/{sha}?recursive=1")
    files = {x["path"]: x["sha"] for x in tree["tree"] if x["path"].endswith(".md")}
    scan("Books", [[p] for p in files], [t.replace(" ", "-") for t in stems], sha=sha,
         truncated=tree["truncated"])
    # Code search uses an asynchronous index of the default branch. Only
    # present hits whose blob is also in the pinned Books tree.
    terms = list(dict.fromkeys(terms))
    for index, term in enumerate(terms):
        query = f'repo:{ORG}/trureturing-books path:books extension:md in:file "{term}"'
        try:
            data = get("search/code?" + urlencode(dict(q=query, per_page=30)))
            items = data["items"]
            hits = [[x["path"]] for x in items if files.get(x["path"]) == x["sha"]]
            scan("Books text " + term, hits, sha=sha, indexedHits=data["total_count"],
                 unverified=len(items) - len(hits), incomplete=data["incomplete_results"],
                 truncated=tree["truncated"] or len(items) < data["total_count"])
        except (OSError, subprocess.SubprocessError, ValueError, KeyError) as err:
            remaining = terms[index:]
            try:
                return archive_books(sha, files, remaining, tree["truncated"], str(err))
            except (OSError, subprocess.SubprocessError, tarfile.TarError, zlib.error, EOFError,
                    ValueError) as fallback:
                print(json.dumps(dict(failed="Books text", terms=remaining, sha=sha,
                                      searchError=str(err), error=str(fallback))))
                return True
    return False


def book_activity(kind, terms):
    """Read open work separately from the indexed chapters on the default branch."""
    items = get(f"{BOOKS}/{kind}?state=open&sort=updated&direction=desc&per_page=100")
    pattern = re.compile("|".join(map(re.escape, terms)), re.I)
    hits, heads = [], {}
    skipped = 0
    for item in items:
        # The issues endpoint includes PRs. The pulls endpoint also gives the
        # revision to inspect, including for work on top of another open PR.
        if kind == "issues" and "pull_request" in item:
            skipped += 1
            continue
        body = re.sub(r"<!--.*?-->|https?://\S+", " ", item["body"] or "", flags=re.S)
        prose = " ".join((item["title"] + " " + body).split())
        match = pattern.search(prose)
        if match:
            url = item["html_url"]
            hits.append([url, item["updated_at"], match[0], item["title"],
                         prose[max(0, match.start() - 60):match.end() + 100]])
            if kind == "pulls":
                heads[url] = item["head"]["sha"]
    print(json.dumps(dict(feed="Books open " + kind, sampled=len(items) - skipped,
                          hits=hits, headSha=heads, skippedPulls=skipped,
                          atLimit=len(items) == 100), ensure_ascii=False))


ARXIV = re.compile(r"\b(?:arxiv\.org/(?:abs|pdf|html)/|arxiv:\s*|10\.48550/arxiv\.)"
                   r"(\d{4}\.\d{4,5})(?:v\d+)?\b",
                   re.I)
L4H = re.compile(r"(?<![A-Za-z0-9_-])L4H-\d{8}-\d{6}-[A-Za-z0-9_-]+")


def index_sources(mentions, url, text, problem_ids=()):
    """Index all mentions and return the first exact ID from this round's sample."""
    for paper in ARXIV.findall(text):
        mentions.setdefault(paper, set()).add(url)
    problems = L4H.findall(text)
    for problem in problems:
        mentions.setdefault(problem, set()).add(url)
    return next((pid for pid in problems if pid in problem_ids), None)


def origin_reference(item):
    index = item["literature"]["origin"]["referenceIndex"]
    if type(index) is not int or index < 0:
        raise ValueError("Invalid origin reference index")
    ref = item["references"][index]
    if not ref["url"]:
        raise ValueError("Missing origin URL")
    return ref


def nearby_questions(item, paper, mentions):
    """Neighboring registrations can share a paper across different subjects."""
    pid = item["problemId"]
    authors = set(item["literature"].get("originalAuthors") or [])
    result = dict(sampled={}, hits={}, errors={})
    if not authors:
        result["skipped"] = "No original authors"
        return result
    api = "https://lean4human.org/api/v1/problems"
    candidates = set()
    for side in ("before", "after"):
        query = urlencode({"status": "unproved", "limit": 50, side: pid})
        try:
            rows = get(api + "?" + query)["problems"]
            result["sampled"][side] = len(rows)
            for row in rows:
                other = row["problemId"]
                names = (row.get("literature") or {}).get("originalAuthors") or []
                if other != pid and authors.intersection(names):
                    candidates.add(other)
        except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError,
                AttributeError) as err:
            result["errors"][side] = str(err)
    result["candidates"] = len(candidates)
    for other in sorted(candidates):
        try:
            if not L4H.fullmatch(other):
                raise ValueError("Invalid problem ID")
            problem = get(api + "/" + other)
            if problem["problemId"] != other or problem["status"] != "unproved":
                raise ValueError("Problem ID or status changed")
            ref = origin_reference(problem)
            match = ARXIV.search(ref["url"])
            if not match or match[1] != paper:
                continue
            hit = dict(title=problem["title"], url=ref["url"], locator=ref.get("locator"),
                       sampledProblemMentions=sorted(mentions.get(other, ())))
            result["hits"][other] = hit
            # An opening can contain a proof or a reduction before anyone replies.
            items = get(f"repos/lean4human/{other}/issues?state=all&sort=updated&per_page=30")
            hit["discussions"] = [[x["html_url"], x["state"], x["title"]] for x in items]
        except (OSError, subprocess.SubprocessError, ValueError, KeyError, IndexError,
                TypeError, AttributeError) as err:
            result["errors"][other] = str(err)
    return result


def problem_sources(origins, mentions):
    """Locate the exact settled clause before looking for other questions in its source."""
    failed = False
    for subject, candidates in origins.items():
        if not candidates:
            continue
        hits, details, errors = [], {}, {}
        # Give less discussed sources a chance even when the newest results
        # have already generated requests. A citation alone settles no clause.
        # Dated IDs from several feeds arrive out of order. Prefer newer
        # registrations within each group of mentioned or unmentioned IDs.
        for pid in sorted(candidates, key=lambda p: (p not in mentions, p), reverse=True)[:3]:
            try:
                if not L4H.fullmatch(pid):
                    raise ValueError("Invalid problem ID")
                item = get("https://lean4human.org/api/v1/problems/" + pid)
                if item["problemId"] != pid or item["status"] not in ("proved", "disproved"):
                    raise ValueError("Problem ID or status changed")
                ref = origin_reference(item)
                url = ref["url"]
                paper = ARXIV.search(url)
                solution = item.get("acceptedSolution") or {}
                details[pid] = dict(acceptedPR=solution.get("pullRequestUrl"),
                                    sampledProblemMentions=sorted(mentions.get(pid, ())),
                                    paper=paper[1] if paper else None,
                                    sampledPaperMentions=sorted(mentions.get(paper[1], ())) if paper else [])
                hits.append([pid, item["status"], url, ref.get("locator")])
                if paper:
                    nearby = nearby_questions(item, paper[1], mentions)
                    details[pid]["nearbyUnproved"] = nearby
                    failed |= bool(nearby["errors"])
            except (OSError, subprocess.SubprocessError, ValueError, KeyError, IndexError,
                    TypeError, AttributeError) as err:
                errors[pid] = str(err)
                failed = True
        print(json.dumps(dict(feed="Lean4Human sources " + subject, sampled=len(hits) + len(errors),
                              eligible=len(candidates), hits=hits, details=details, errors=errors),
                         ensure_ascii=False))
    return failed


def papers(category, mentions, seen=None, pages=(1, 1)):
    first, last = pages
    start, count = 10 * (first - 1), 10 * (last - first + 1)
    params = dict(search_query="cat:" + category, sortBy="submittedDate",
                  sortOrder="descending", max_results=count)
    if start:
        params["start"] = start
    query = urlencode(params)
    root = get("https://export.arxiv.org/api/query?" + query, xml=True)
    rows = [[entry.findtext("{*}" + key) for key in ("id", "updated", "title")]
            for entry in root.findall("{*}entry")]
    if not rows or any("arxiv.org/api/errors" in row[0] for row in rows):
        raise ValueError("empty or invalid arXiv result")
    # Match only the Atom entry's own ID. Abstracts can cite unrelated papers.
    cited, earlier = {}, {}
    for url, _, _ in rows:
        match = ARXIV.search(url)
        if not match:
            continue
        paper = match[1]
        if paper in mentions:
            cited[url] = sorted(mentions[paper])
        if seen is not None:
            feeds = seen.setdefault(paper, set())
            if feeds - {category}:
                earlier[url] = sorted(feeds - {category})
            feeds.add(category)
    scan(category, rows, firstRank=start + 1, requested=count,
         sampledMentions=cited, earlierFeeds=earlier)


QUESTION = re.compile(r"\b(?:open (?:questions?|problems?)|(?:questions?|problems?) open|"
                      r"can we(?= [^?.!]*\?)|(?:remains?|leave|is|left) "
                      r"open|future (?:work|research)|next step|we conjecture|"
                      r"(?:interesting|natural) (?:to|question))\b", re.I)
QUESTION_LIST = re.compile(r"\b(?:open (?:questions|problems)|(?:questions|problems) "
                           r"(?:remain |are )?open)\b", re.I)
SCOPE = r"(?:proof|result|theorem|analysis|method)"
LIMITATION_LIST = re.compile(rf"\bnot covered by (?:our|this) {SCOPE}[.:]?$", re.I)
LIMITATION = re.compile(rf"\b(?:not covered by (?:our|this) {SCOPE}|"
                        rf"our {SCOPE} does not (?:cover|extend to)|"
                        r"we (?:do not|cannot) (?:prove|establish|resolve) (?:whether|the converse)|"
                        r"we have not (?:proved|established|checked) (?:whether|that)|"
                        r"(?:needs?|requires?) a proof we have not (?:given|done))\b", re.I)
RESOLUTION = re.compile(r"\b(?:resolv(?:e[ds]?|ing)|answer(?:s|ed|ing)?|"
                        r"settl(?:e[ds]?|ing)|solv(?:e[ds]?|ing))\s+"
                        r"(?:(?:an?|the|this|that|long-standing)\s+)*open (?:question|problem)s?\b", re.I)


class PaperQuestions(HTMLParser):
    """Keep bounded excerpts from LaTeXML paragraphs and named statements."""

    def __init__(self):
        super().__init__()
        self.anchor = None
        self.sampled = 0
        self.hits = []
        self.limitations = []
        self.list_intro = False
        self.lists = []
        self.statement_depth = 0

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        classes = (attrs.get("class") or "").split()
        if tag == "div":
            if self.statement_depth:
                self.statement_depth += 1
            elif "ltx_theorem" in classes:
                self.statement_depth = 1
                self.statement_id = attrs.get("id")
                self.statement = []
                self.statement_math = False
                self.has_heading = False
                self.statement_start = len(self.hits)
        if self.statement_depth and "ltx_title_theorem" in classes:
            self.has_heading = True
        if self.statement_depth and tag == "math":
            self.statement.append(attrs.get("alttext") or "[math]")
            self.statement_math = True
        if tag in ("ol", "ul"):
            self.lists.append(self.list_intro)
        if tag not in ("div", "span"):
            self.list_intro = False
        if tag == "p" and "ltx_p" in classes:
            self.anchor = attrs.get("id") or ""
            self.parts = []
            self.math = False
        elif self.anchor is not None and tag == "math":
            self.parts.append(attrs.get("alttext") or "[math]")
            self.math = True  # Skip the rendered copy and the TeX annotation.

    def handle_data(self, data):
        if self.statement_depth and not self.statement_math:
            self.statement.append(data)
        if self.anchor is not None and not self.math:
            self.parts.append(data)
        elif data.strip():
            self.list_intro = False

    def handle_endtag(self, tag):
        if self.statement_depth:
            if tag == "math":
                self.statement_math = False
            elif tag in ("h3", "h4", "h5", "h6", "p"):
                self.statement.append(" ")
            elif tag == "div":
                self.statement_depth -= 1
                if not self.statement_depth and self.statement_id and self.has_heading:
                    # Include display math outside the paragraph. A reference
                    # to a conjecture inside an ordinary theorem is not a cue.
                    text = " ".join("".join(self.statement).split())
                    label = re.match(r"(?:Open )?(?:Conjecture|Question|Problem)\b", text, re.I)
                    if label:
                        self.hits.insert(self.statement_start, (self.statement_id, label[0], text[:640]))
        if tag in ("ol", "ul", "li", "section"):
            self.list_intro = False
            if tag in ("ol", "ul") and self.lists:
                self.lists.pop()
        if self.anchor is None:
            return
        if tag == "math":
            self.math = False
        if tag == "p":
            self.sampled += 1
            text = " ".join("".join(self.parts).split())
            self.list_intro = False
            if QUESTION_LIST.search(text[-120:]) and not RESOLUTION.search(text):
                self.list_intro = "question list"
            elif LIMITATION_LIST.search(text):
                self.list_intro = "limitation list"
            end = 0
            # A list item can state a problem as an imperative without any cue.
            kind = self.lists[-1] if self.lists else None
            if kind == "question list" and text:
                self.hits.append((self.anchor, "question list", text[:640]))
                end = 640
            # A limitation of one proof is not necessarily an open question.
            if kind == "limitation list" and text:
                self.limitations.append((self.anchor, kind, text[:640]))
            elif cue := LIMITATION.search(text):
                start = max(0, cue.start() - 160)
                self.limitations.append((self.anchor, cue[0], text[start:start + 640]))
            for match in QUESTION.finditer(text):
                if match.end() <= end:
                    continue
                start = max(0, match.start() - 160)
                end = start + 640
                self.hits.append((self.anchor, match[0], text[start:end]))
            self.anchor = None


def pdf_questions(paper, html_error):
    """Recover page-level cues when the pinned revision lacks readable HTML."""
    from pypdf import PdfReader

    url = "https://arxiv.org/pdf/" + paper
    result = subprocess.run(["curl", "-qfsSL", "--max-time", "35", url],
                            check=True, stdout=subprocess.PIPE)
    reader = PdfReader(io.BytesIO(result.stdout))
    hits, limitations, unread = [], [], []
    for number, page in enumerate(reader.pages, 1):
        text = " ".join((page.extract_text() or "").replace("\x00", " ").split())
        if not text:
            unread.append(number)
            continue
        link = f"{url}#page={number}"
        for pattern, rows in ((QUESTION, hits), (LIMITATION, limitations)):
            end = 0
            for match in pattern.finditer(text):
                if match.end() <= end:
                    continue
                start = max(0, match.start() - 160)
                end = start + 640
                rows.append([link, match[0], text[start:end]])
    sampled = len(reader.pages) - len(unread)
    if not sampled:
        raise ValueError("No extractable PDF pages")
    return dict(feed="arXiv question cues", paper=paper, source="pdf", htmlError=html_error,
                sampled=sampled, sampledUnit="pages", unreadPages=unread, hits=hits,
                limitations=limitations,
                resolutionLanguage=[link for link, _, text in hits if RESOLUTION.search(text)])


def questions(ids):
    """Check distinct pinned revisions independently, including cross-listed papers."""
    failed = False
    for index, paper in enumerate(dict.fromkeys(ids)):
        if index:
            time.sleep(3)
        url = "https://arxiv.org/html/" + paper
        try:
            result = subprocess.run(["curl", "-qfsSL", "--max-time", "25", url],
                                    check=True, stdout=subprocess.PIPE)
            parser = PaperQuestions()
            parser.feed(result.stdout.decode())
            parser.close()
            if not parser.sampled:
                raise ValueError("No LaTeXML paragraphs found")
            hits = [[url + ("#" + anchor if anchor else ""), cue, excerpt]
                    for anchor, cue, excerpt in parser.hits]
            limitations = [[url + ("#" + anchor if anchor else ""), cue, excerpt]
                           for anchor, cue, excerpt in parser.limitations]
            resolutions = [link for link, _, excerpt in hits if RESOLUTION.search(excerpt)]
            print(json.dumps(dict(feed="arXiv question cues", paper=paper,
                                  sampled=parser.sampled, hits=hits, limitations=limitations,
                                  resolutionLanguage=resolutions), ensure_ascii=False))
        except (OSError, subprocess.SubprocessError, ValueError) as err:
            try:
                row = pdf_questions(paper, str(err))
            except Exception as pdf_err:
                # A missing optional reader or a malformed PDF must not hide later IDs.
                failed = True
                row = dict(failed="arXiv question cues", paper=paper, error=str(err),
                           pdf="https://arxiv.org/pdf/" + paper, pdfError=str(pdf_err))
            print(json.dumps(row, ensure_ascii=False))
    return int(failed)


def main_paper_leads(ids, terms):
    """Search trureturing before the slower full Research and Requests scans."""
    failed = False
    searches = [("title,body,comments", paper) for paper in ids]
    searches.extend(("title", term) for term in dict.fromkeys(terms))
    for fields, phrase in searches:
        query = f'repo:{ORG}/trureturing in:{fields} "{phrase}"'
        try:
            data = get("search/issues?" + urlencode(dict(q=query, per_page=100)))
            hits = []
            for item in data["items"]:
                text = item["title"] + "\n" + (item["body"] or "")
                links = sorted(set(ARXIV.findall(text)).intersection(ids))
                pr = item.get("pull_request")
                hits.append(dict(url=item["html_url"], title=item["title"],
                                 kind="pull" if pr else "issue", state=item["state"],
                                 mergedAt=pr.get("merged_at") if pr else None,
                                 citedPapers=links))
            row = dict(feed="trureturing leads", query=query, hits=hits, sampled=len(hits),
                       total=data["total_count"], incomplete=data["incomplete_results"],
                       truncated=data["total_count"] > len(hits))
        except (OSError, subprocess.SubprocessError, ValueError, KeyError) as err:
            failed = True
            row = dict(failed="trureturing leads", query=query, error=str(err))
        print(json.dumps(row, ensure_ascii=False), flush=True)
    return failed


def check_papers(ids):
    """Read issue bodies directly. GitHub text search can miss Markdown link targets."""
    first = min(ids)
    since = f"20{first[:2]}-{first[2:4]}-01T00:00:00Z"
    for repo in ("trureturing-research", "trureturing-requests"):
        prefix = f"https://github.com/{ORG}/{repo}/issues/"
        for replies in (False, True):
            path = f"repos/{ORG}/{repo}/issues" + ("/comments" if replies else "")
            params = dict(sort="updated", direction="asc", since=since, per_page=100)
            if not replies:
                params["state"] = "all"
            seen, hits = set(), {paper: [] for paper in ids}
            page = 1
            while True:
                items = get(path + "?" + urlencode(dict(params, page=page)))
                for item in items:
                    url = item["html_url"]
                    if "pull_request" in item or not url.startswith(prefix) or url in seen:
                        continue  # The Issues API also returns PRs and PR replies.
                    seen.add(url)
                    text = item.get("title", "") + "\n" + (item["body"] or "")
                    for paper in set(ARXIV.findall(text)).intersection(ids):
                        hits[paper].append([url, item["updated_at"], item.get("state"),
                                            item.get("title", "reply")])
                if len(items) < 100:
                    break
                page += 1
            for paper, rows in hits.items():
                print(json.dumps(dict(feed=repo + (" replies" if replies else " issues"),
                                      sampled=len(seen), hits=rows, paper=paper, since=since),
                                 ensure_ascii=False), flush=True)


def request_urls(body):
    return re.findall(rf"https://github\.com/{ORG}/trureturing-requests/issues/[1-9][0-9]*", body)


def receipt_text(url):
    return f"The formalization request and acceptance criteria are in {url}."


def read_receipts(targets):
    """Read issue bodies named by publisher receipts in one bounded query."""
    fields = []
    for url in sorted(targets):
        number = int(url.rsplit("/", 1)[1])
        fields.append(f"r{number}:issue(number:{number}){{url number title state body}}")
    query = ('query { repository(owner:"' + ORG + '",name:"trureturing-requests"){'
             + " ".join(fields) + "} }")
    data = json.loads(subprocess.check_output(
        ["gh", "api", "graphql", "-f", "query=" + query], timeout=30))
    return [item for item in data["data"]["repository"].values() if item]


def fill_reply_gaps(openings, comments):
    """Check older discussions displaced by other issues and PRs in the global feed."""
    counts = Counter(c["html_url"].split("#")[0] for c in comments)
    gaps = {url for url, (_, total) in openings.items() if counts[url] < total}
    if not gaps:
        return {}
    fields = []
    for url in sorted(gaps):
        n = int(url.rsplit("/", 1)[1])
        fields.append(f"r{n}:issue(number:{n})" +
                      "{url comments(last:20){totalCount nodes{url updatedAt body}}}")
    query = ('query { repository(owner:"' + ORG + '",name:"trureturing-research"){'
             + " ".join(fields) + "} }")
    try:
        data = json.loads(subprocess.check_output(
            ["gh", "api", "graphql", "-f", "query=" + query], timeout=30))
        seen = {c["html_url"] for c in comments}
        for item in data["data"]["repository"].values():
            if not item:
                continue
            url, replies = item["url"], item["comments"]
            for row in replies["nodes"]:
                if row["url"] not in seen:
                    comments.append(dict(html_url=row["url"], updated_at=row["updatedAt"],
                                         body=row["body"]))
                    seen.add(row["url"])
                    counts[url] += 1
            if counts[url] == replies["totalCount"]:
                gaps.discard(url)
    except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as err:
        return dict(partialThreads=sorted(gaps), replyLookupError=str(err))
    return dict(partialThreads=sorted(gaps))


def review_order(review, paired, citations, hits, unresolved, partial):
    """Rank threads by sampled links. Keep every uncovered permalink in review."""
    handed_off = {source.split("#")[0] for source, *_ in paired}
    mentioned = {source.split("#")[0] for source, *_ in citations}
    mentioned.update(hit["source"].split("#")[0] for hit in hits if hit["mentions"])
    mentioned.update(thread for thread, _ in unresolved)
    mentioned.update(partial)
    order = dict(noSampledLink=[], checkReferences=[], followUps=[])
    for thread in review:
        if thread in handed_off:
            order["followUps"].append(thread)
        elif thread in mentioned:
            order["checkReferences"].append(thread)
        else:
            order["noSampledLink"].append(thread)
    return order


def handoff_links(references, terms, openings, mentions, comments=None, *, problem_ids=()):
    """Distinguish a citation of prior work from a two-way issue link."""
    discovery = comments is None
    extra = {}
    if discovery:
        comments = get(f"repos/{ORG}/trureturing-research/issues/comments?"
                       "sort=updated&direction=desc&per_page=100")
        extra = fill_reply_gaps(openings, comments)
    replies, hits, receipts = {}, [], set()
    topics = {url: term for url, (term, _) in openings.items()}
    for comment in comments:
        link = comment["html_url"]
        thread = link.split("#")[0]
        if not thread.startswith(f"https://github.com/{ORG}/trureturing-research/issues/"):
            continue  # The repository comments endpoint also includes PR discussions.
        body = comment["body"] or ""
        problem = index_sources(mentions, link, body, problem_ids)
        targets = request_urls(body)
        for url in targets:
            replies.setdefault((thread, url), link)
        prose = re.sub(r"https?://\S+|trureturing", " ", body, flags=re.I)
        match = next((t for t in terms if t.casefold() in prose.casefold()), problem)
        # A proof need not repeat the topic of its parent. Ignore only the
        # publisher's standalone receipt, never prose containing a request URL.
        receipt = len(targets) == 1 and body.strip() == receipt_text(targets[0])
        if receipt:
            receipts.add((thread, targets[0]))
        if not receipt and (match or thread in topics):
            hits.append(dict(source=link, updated=comment["updated_at"],
                             term=match or topics[thread], matchedIn="reply" if match else "opening",
                             mentions=sorted(set(targets))))

    # The two recent windows advance at different rates. A receipt alone
    # cannot tell us which proof (opening or reply) the request actually cites.
    known = {target for _, target, _ in references}
    # Older handoffs used prose rather than the publisher's standalone line.
    # Require the target to cite the same thread before pairing either kind.
    links = receipts | {(thread, url) for thread, url in replies if thread in topics}
    missing = sorted({target for _, target in links} - known)
    if discovery and missing:
        try:
            items = [item for i in range(0, len(missing), 100)
                     for item in read_receipts(missing[i:i + 100])]
            extra["receiptLookups"] = len(items)
            references = references + [
                [source, item["url"], item["state"].lower()]
                for item in items for source in request_sources(item)
                if (source.split("#")[0], item["url"]) in links]
        except (OSError, subprocess.SubprocessError, ValueError, KeyError, TypeError) as err:
            extra["backlinkError"] = str(err)
    cited = {}
    paired, citations = [], []
    for source, target, state in references:
        cited.setdefault(source, []).append(target)
        reply = replies.get((source.split("#")[0], target))
        if reply:
            paired.append([source, target, state, reply])
            receipts.discard((source.split("#")[0], target))
        else:
            citations.append([source, target, state])
    # Group the reading list by thread, but compare exact proof permalinks.
    # A request for the opening never consumes an independent proof in a reply.
    linked = {source for source, _, _, _ in paired}
    review = {url: [url] for url in topics if url not in linked}
    for hit in hits:
        link = hit["source"]
        hit["citedBy"] = cited.get(link, [])
        if link not in linked:
            review.setdefault(link.split("#")[0], []).append(link)
    return dict(handoffs=paired, citations=citations, researchCommentsSampled=len(comments),
                researchReplies=hits, reviewByThread=review,
                reviewOrder=review_order(review, paired, citations, hits, receipts,
                                         extra.get("partialThreads", [])),
                unresolvedReceipts=sorted(receipts), **extra)


def request_sources(item):
    return sorted(set(re.findall(
        rf"https://github\.com/{ORG}/trureturing-research/issues/\d+"
        r"(?:#issuecomment-\d+)?", item["body"] or "")))


def related_problems(opening, comments, recent, refs):
    """Show other results on the same Lean4Human problem without pairing them."""
    def ids(item):
        return set(L4H.findall(item.get("title", "") + "\n" + (item["body"] or "")))

    problems = ids(opening)
    for comment in comments:
        problems.update(ids(comment))
    if not problems:
        return {}
    excluded = {opening["html_url"]} | {target for _, target, _ in refs}
    related = {pid: [] for pid in sorted(problems)}
    samples = {"requests": recent}
    result = {"relatedByProblem": related}
    try:
        samples["research"] = get(f"repos/{ORG}/trureturing-research/issues?state=all&per_page=100")
    except (OSError, subprocess.SubprocessError, ValueError, KeyError) as err:
        result["relatedResearchError"] = str(err)
    result["relatedSampled"] = {}
    for repo, items in samples.items():
        issues = [item for item in items if "pull_request" not in item]
        result["relatedSampled"][repo] = len(issues)
        for item in issues:
            if item["html_url"] not in excluded:
                for pid in ids(item) & problems:
                    related[pid].append([item["html_url"], item["state"], item["title"]])
    return result


def thread_items(number):
    """Use the same evidence for targeted scouting and pre-publication checks."""
    path = f"repos/{ORG}/trureturing-research/issues/{number}"
    opening = get(path)
    url = opening["html_url"]
    if "pull_request" in opening or url != f"https://github.com/{ORG}/trureturing-research/issues/{number}":
        raise ValueError("Expected a Research issue.")
    comments = {}
    for offset in range(0, opening["comments"], 100):
        page = get(f"{path}/comments?per_page=100&page={offset // 100 + 1}")
        comments.update((c["html_url"], c) for c in page)
    if len(comments) != opening["comments"]:
        raise ValueError("Research reply count changed. Recheck this thread.")

    query = f'repo:{ORG}/trureturing-requests is:issue in:body "trureturing-research/issues/{number}"'
    found = {}
    for page in range(1, 11):  # GitHub search exposes at most 1000 results.
        params = urlencode(dict(q=query, per_page=100, page=page))
        data = get("search/issues?" + params)
        found.update((x["html_url"], x) for x in data["items"])
        if data["incomplete_results"] or data["total_count"] > 1000:
            raise ValueError("Incomplete Requests index. Check on GitHub before filing.")
        if len(found) == data["total_count"]:
            break
        if len(data["items"]) < 100:
            raise ValueError("Requests index changed. Recheck this thread.")
    else:
        raise ValueError("Incomplete Requests pagination.")
    # Reconcile fresh writes before the search index catches up.
    recent = get(f"repos/{ORG}/trureturing-requests/issues?state=all&per_page=100")
    found.update((x["html_url"], x) for x in recent if "pull_request" not in x)
    # Search can miss an old request even when its body links back to the proof.
    # The publisher can reuse a link in the opening or in a substantive reply.
    linked = set(request_urls(opening["body"] or ""))
    for comment in comments.values():
        linked.update(request_urls(comment["body"] or ""))
    missing = sorted(linked - found.keys())
    for offset in range(0, len(missing), 100):
        batch = missing[offset:offset + 100]
        items = read_receipts(batch)
        absent = set(batch) - {item["url"] for item in items}
        if absent:
            raise ValueError("Incomplete linked Requests lookup. Check " + ", ".join(sorted(absent)))
        for item in items:
            found[item["url"]] = dict(item, html_url=item["url"], state=item["state"].lower())
    return opening, comments, recent, found


def check_thread(number):
    """Reconcile one candidate outside the two recent activity windows."""
    opening, comments, recent, found = thread_items(number)
    url = opening["html_url"]
    refs = [[s, target, x["state"]] for target, x in found.items()
            for s in request_sources(x) if s.split("#")[0] == url]
    rows = [[url, opening["updated_at"], opening["state"], "thread", opening["title"]]]
    links = handoff_links(refs, [], {url: ("thread", len(comments))}, {}, list(comments.values()))
    links.update(related_problems(opening, comments.values(), recent, refs))
    scan("Research thread", rows, requests={t: found[t]["title"] for _, t, _ in refs}, **links)


def threads(query, terms, openings, mentions, *, problem_ids=()):
    params = urlencode(dict(q=query, sort="updated", order="desc", per_page=100))
    data = get("search/issues?" + params)
    rows, references = [], []
    for x in data["items"]:
        body = x["body"] or ""
        url = x["html_url"]
        problem = None
        if url.startswith(f"https://github.com/{ORG}/trureturing-"):
            problem = index_sources(mentions, url, x["title"] + "\n" + body, problem_ids)
        if f"/{ORG}/trureturing-requests/issues/" in url:
            for source in request_sources(x):
                references.append([source, url, x["state"]])
        # "turing" occurs in every trureturing link. Keep broad stems for titles
        # and Lean4Human repository names, use specific phrases in prose.
        title = x["title"]
        if "/lean4human/" in url:
            title += " " + url
        prose = re.sub(r"https?://\S+|trureturing", " ", body, flags=re.I)
        match = next((term for term in terms if term.casefold() in title.casefold()), None)
        # A proof can name a sampled registration only in its source link.
        # Keep it in review until the usual reciprocal link check succeeds.
        if not match:
            match = next((term for term in terms
                          if term not in {"comput", "automat"}
                          and term.casefold() in prose.casefold()), problem)
        if match:
            rows.append([url, x["updated_at"], x["state"], match, x["title"]])
            if query == f"repo:{ORG}/trureturing-research is:issue":
                openings[url] = (match, x["comments"])
    links = dict(handoffs=[])
    failed = False
    if query == f"repo:{ORG}/trureturing-requests is:issue":
        try:
            links = handoff_links(references, terms, openings, mentions, problem_ids=problem_ids)
            failed = "backlinkError" in links or "replyLookupError" in links
        except (OSError, subprocess.SubprocessError, ValueError, KeyError) as err:
            links.update(citations=references, backlinkError=str(err))
            failed = True
        # A registration can be cited for a different clause of the same question.
        # Preserve the exact links without treating them as handoffs.
        links["sampledProblemMentions"] = {
            pid: sorted(urls) for pid, urls in mentions.items() if pid.startswith("L4H-")
        }
    print(json.dumps(dict(feed=query, sampled=len(data["items"]), hits=rows,
                          total=data["total_count"], **links,
                          incomplete=data["incomplete_results"]), ensure_ascii=False))
    return failed


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--term", action="append")
    parser.add_argument("--arxiv-pages", type=int, nargs=2, metavar=("FIRST", "LAST"),
                        help="Inclusive pages of ten per category, newest first (default 1 1)")
    parser.add_argument("--questions", metavar="IDvN", action="append",
                        help="Locate arXiv question cues in pinned HTML or PDF via pypdf (repeatable)")
    parser.add_argument("--paper", metavar="ID", action="append",
                        help="Check arXiv IDs across the three repositories. Add --term for "
                             "author names or phrases in trureturing titles (repeatable)")
    parser.add_argument("--thread", type=int, metavar="NUMBER",
                        help="Check all replies and indexed Requests for one Research issue")
    parser.add_argument("--library", metavar="CHECKOUT",
                        help="Search local trureturing filenames for --term aliases instead of feeds")
    args = parser.parse_args()
    if args.arxiv_pages:
        if args.questions or args.paper or args.thread is not None or args.library is not None:
            parser.error("Use --arxiv-pages only with discovery feeds.")
        first, last = args.arxiv_pages
        if not 1 <= first <= last or last - first >= 200 or last > 3000:
            parser.error("Request 1 to 200 consecutive pages between 1 and 3000.")
    if args.questions:
        if args.term or args.paper or args.thread is not None or args.library is not None:
            parser.error("Use --questions separately from other scans.")
        for value in args.questions:
            if not re.fullmatch(r"[0-9]{2}(?:0[1-9]|1[0-2])\.[0-9]{4,5}v[1-9][0-9]*", value):
                parser.error("Expected a versioned arXiv ID such as 2612.39775v1.")
        return questions(args.questions)
    if args.paper:
        if args.thread is not None or args.library is not None:
            parser.error("Use --paper separately from --thread and --library.")
        terms = [term.strip() for term in args.term or []]
        if any(not term or re.search(r'["\\\r\n]', term) for term in terms):
            parser.error("Supply plain title phrases for --paper with --term.")
        ids = set()
        for value in args.paper:
            match = ARXIV.fullmatch("arxiv:" + value)
            if not match or not 1 <= int(match[1][2:4]) <= 12:
                parser.error("Expected a modern arXiv ID such as 2612.19321v1.")
            ids.add(match[1])
        failed = main_paper_leads(sorted(ids), terms)
        try:
            check_papers(sorted(ids))
        except (OSError, subprocess.SubprocessError, ValueError, KeyError) as err:
            print(json.dumps(dict(failed="Paper check", papers=sorted(ids), error=str(err))))
            return 1
        return int(failed)
    if args.thread is not None:
        if args.thread < 1 or args.term or args.library:
            parser.error("Use --thread with a positive Research issue number on its own.")
        try:
            check_thread(args.thread)
        except (OSError, subprocess.SubprocessError, ValueError, KeyError) as err:
            print(json.dumps(dict(failed="Research thread", number=args.thread, error=str(err))))
            return 1
        return 0
    if args.library:
        if not args.term:
            parser.error("--library requires --term")
        library(args.library, args.term)
        return 0
    terms = args.term or DEFAULTS
    stems = terms if args.term else terms + ["comput", "automat", "turing", "period set",
                                            "complexity", "algorithm", "rule 110", "half-duplex",
                                            "sorting", "cellular automaton", "finite-state",
                                            "palindrom", "reset word", "word break", "formal language"]
    print(json.dumps(dict(utc=datetime.now(timezone.utc).isoformat(), terms=terms)))
    feeds = [(problems, (s, "", stems)) for s in ("proved", "disproved")]
    feeds += [(problems, ("all", t)) for t in terms]
    if not args.term:
        feeds += [(problems, ("all", "", None, subject)) for subject in SUBJECTS]
    openings, mentions, origins = {}, {}, {}
    feeds.append((books, (stems, terms)))
    book_terms = args.term or ["无前驱", "元胞自动机", "自动机", "图灵机", "可计算性",
                               "计算复杂性", "计算复杂度", "通信复杂度", "停机问题",
                               "cellular automaton", "predecessor certificate", "turing machine",
                               "computability", "automaton", "complexity", "algorithm", *DEFAULTS]
    feeds += [(book_activity, (kind, book_terms)) for kind in ("issues", "pulls")]
    feeds.append((threads, ("org:lean4human is:public comments:>0", stems, openings)))
    feeds += [(threads, (f"repo:{ORG}/trureturing-{repo} is:issue", stems, openings))
              for repo in ("research", "requests")]
    if not args.term:
        feeds.append((problem_sources, (origins, mentions)))
    pages = args.arxiv_pages or (1, 1)
    feeds += [(papers, (c,)) for c in ("cs.CC", "cs.FL", "cs.LO", "cs.DS", "cs.GT")]
    seen_papers = {}
    failed = False
    requested_paper = False
    seen_problems = set()
    for fn, params in feeds:
        if fn is papers:
            if requested_paper:
                time.sleep(3)  # arXiv API guidance for consecutive requests
            requested_paper = True
        try:
            context = {"mentions": mentions} if fn in (threads, papers) else {}
            if fn is papers:
                context["seen"] = seen_papers
                context["pages"] = pages
            if fn is threads and not args.term:
                context["problem_ids"] = seen_problems
            if fn is problems:
                context.update(seen=seen_problems, origins=None if args.term else origins)
            if fn(*params, **context):
                failed = True
        except (OSError, subprocess.SubprocessError, ValueError, KeyError, ET.ParseError) as err:
            print(json.dumps(dict(failed=fn.__name__, args=params, error=str(err))))
            failed = True
    return int(failed)


if __name__ == "__main__":
    sys.exit(main())
