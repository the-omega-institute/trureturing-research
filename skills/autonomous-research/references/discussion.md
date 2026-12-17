# Resume a discussion

For a named issue here, read the opening with `gh api repos/the-omega-institute/trureturing-research/issues/NUMBER --jq '.html_url,.state,.title,.body,.comments'`. The repository list mixes issues with PRs and can miss older threads. Use [issue search](issue-search.md) for related work and duplicate checks.

**Index replies on the first comments GET**, even if the opening reports zero. Prefer `gh api -i` when allowed. For anonymous reads use curl for both the opening and comments. Set `url` to the corresponding public API URL and use the matching filter. With curl 7.84+ in bash or zsh run

```sh
set -o pipefail
curl -qfsS -w '%{stderr}Link: %header{link}\n' "$url" | jq -er "$filter"
```

Check exit status and output for each read. Count failed attempts. A failed request, missing output or malformed page leaves coverage unknown. Only a successful empty array shows an empty page. Avoid opening `/dev/stderr` as a file under capture.

Use the following filter for comments. Put known numeric comment IDs in `$ids` on every page. Replace `"."` with distinctive phrases or values. Keep the last reply, the last two opening matches and known IDs. For each, include the first two and last two replies citing it. The index gives ID, author, selected IDs cited, display status, original length and opening.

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
