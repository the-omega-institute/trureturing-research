# Resume a discussion

For a named issue here, read the opening with `gh api repos/the-omega-institute/trureturing-research/issues/NUMBER --jq '.html_url,.state,.title,.body,.comments'`. The repository list mixes issues with PRs and can miss older threads. Use [issue search](issue-search.md) for related work and duplicate checks.

**Index replies on the first comments GET**, even if the opening reports zero. Prefer `gh api -i` when allowed. For anonymous reads use curl for both the opening and comments. Set `url` to the corresponding public API URL and use the matching filter. With curl 7.84+ in bash or zsh run

```sh
set -o pipefail
curl -qfsS -w '%{stderr}Link: %header{link}\n' "$url" | jq -er "$filter"
```

Check exit status and output for each read. Count failed attempts. A failed request, missing output or malformed page leaves coverage unknown. Only a successful empty array shows an empty page. Avoid opening `/dev/stderr` as a file under capture.

**Under an output cap**, first count distinct IDs and match the full bodies for the requested terms, corrections and references to matched IDs. Print a compact index of hits. Reserve space for the original assumptions, verdicts and amendments. Select whole paragraphs with their comment IDs and mark gaps. Keep wording and mathematical notation intact, including signs, spacing and delimiters. If the proof cannot fit, attribute the reported result and name the unchecked steps.

For a local snapshot with two reads, replace TOPIC with distinctive phrases. To start from one known comment instead, replace the test inside `select` for `$hits` with `.id == NUMBER`. The header counts rows, distinct IDs, direct hits and total linked IDs including hits. Follow replies citing those hits and replies citing those replies until no new IDs appear. Each row lists its links within that set. Check relevance, unlinked corrections and missing pages separately. Count failed invocations and avoid trailing commands that mask jq errors.

```sh
jq -er --arg re 'TOPIC' '
  if type != "array" then error("expected a comments page") else . end |
  (map(select(.body | test($re;"i")) | .id) | unique) as $hits |
  map(.refs = ([.body | scan("#issuecomment-[0-9]+") |
    ltrimstr("#issuecomment-") | tonumber] | unique)) as $rows |
  def links($ids): [.refs[] | select(. as $r | $ids | index($r) != null)];
  def follow:
    . as $seen |
    ($seen + [$rows[] | select(links($seen) | length > 0) | .id] | unique) |
    if . == $seen then . else follow end;
  ($hits | follow) as $all |
  ([length,(map(.id)|unique|length),($hits|length),($all|length)] | @tsv),
  ($rows[] | select(.id as $id | $all | index($id) != null) |
    [.id,(links($all)|join(",")),(.body|length),.body[:60]] | @tsv)' comments.json
```

On the second read, replace the IDs, terms and character cap below. Use numbered paragraphs to see gaps. Skip oversized passages whole. Do not slice the final output. A missing ID may mean no paragraph fit. If only one read remains, include relevant excerpts in that read.

```sh
jq -er --argjson ids '[ID1,ID2]' --arg re 'TOPIC|correction' --argjson cap 8000 '
  reduce (.[] | select(.id as $i | $ids | index($i) != null) |
    .id as $id | .body | split("\n\n") | length as $n | to_entries[] |
    select(.key == 0 or (.value | test($re;"i"))) |
    "\($id) [\(.key+1)/\($n)]\n\(.value)\n") as $p
    ("excerpts\n"; if (length + ($p|length)) < $cap then . + $p else . end)' comments.json
```

For the standard comments GET, use the following filter. Put known numeric comment IDs in `$ids` on every page. Replace `"."` with distinctive phrases or values. Keep the last reply, the last two opening matches and known IDs. For each, include the first two and last two replies citing it. The index gives ID, author, selected IDs cited, display status, original length and opening.

```sh
filter='
  if type != "array" then error("expected a comments page") else . end |
  [] as $ids |
  ($ids + (.[-1:] | map(.id)) + (map(select(.body[:240] | test(".";"i")) | .id) | .[-2:]) | unique) as $keep |
  map(.refs = [.body | scan("#issuecomment-[0-9]+") | ltrimstr("#issuecomment-") |
    tonumber | select(. as $id | $keep | index($id) != null)] | .refs |= unique) |
  [ $keep[] as $id | map(select(.refs | index($id) != null)) | (.[:2] + .[-2:])[].id ] as $links |
  ($keep + $links | unique) as $show |
  ([length,(map(.id)|unique|length)] | @tsv),
  (.[] | [.id,.user.login,(.refs | join(",")),
    (if (.id as $id | $show | index($id)) == null then "index-only"
     elif (.body | length) > 3000 then "excerpt" else "full" end),
    (.body | length),.body[:48]] | @tsv),
  (.[] | select(.id as $id | $show | index($id) != null) | .html_url, .body[:3000]),
  "end of page"'
gh api -i 'repos/OWNER/REPO/issues/NUMBER/comments?per_page=100' --jq "$filter"
```

Compare the page count and distinct count, then compare unique IDs across pages with the opening count. Follow `rel="last"` for recent evidence and work backward as needed. Check for output truncation even on rows marked full. Inspect intervening citations for corrections. Read decisive excerpts and earlier arguments in full by ID with `gh api repos/OWNER/REPO/issues/comments/ID --jq '.html_url,.body'` or its anonymous equivalent. Report unread replies and pages separately from index coverage.
