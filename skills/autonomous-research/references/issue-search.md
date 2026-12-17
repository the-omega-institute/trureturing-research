# Find related issues

**When asked whether to open an issue**, separate what earlier work settles from why the remaining question merits its own thread. For a nearby case, say what either outcome would change beyond extending a table. If no independent payoff is clear, suggest a test in the existing discussion. Keep the recommendation provisional when coverage is incomplete.

**Anonymous scouting.** Keep the same filters for curl. Apply exclusions before selecting the first two leads. Pipe each response directly into the corresponding jq filter in the same shell command, including the [reply index](discussion.md). Printing raw JSON can truncate the evidence and cost another read.

```sh
set -o pipefail
curl -qfsS -w '%{stderr}Link: %header{link}\n' "$url" | jq -r "$filter"
```

Use the quoted jq program below as the filter for the issue list. Check curl supports the header format (7.84+) and check command success. Count failed reads against the budget.

**When choosing among open issues here**, run this filter on the first GET. For English topic words, replace TOPIC with whole terms including the intended variants, e.g. `graph(s)?|sequence(s)?|word(s)?`. Keep the boundaries around the group so a suffix in an unrelated title cannot displace a lead. For an unrestricted scout replace the entire regex with `"."`. For identifiers or languages without word spacing use a suitable literal or pattern instead. Search full bodies, prioritize title matches and show up to 5000 characters for only the first two leads. Keep the remaining matches visible as excerpts.

```sh
gh api -i 'repos/the-omega-institute/trureturing-research/issues?state=open&sort=updated&per_page=100' --jq '
  "\\b(TOPIC)\\b" as $re |
  map(select(.pull_request == null) | .body //= "") |
  (map(select(.title | test($re;"i"))) +
   map(select((.title | test($re;"i") | not) and (.body | test($re;"i"))))) |
  to_entries[] | (if .key < 2 then 5000 else 160 end) as $limit | .value |
  [.number,.comments,.html_url,.title,
    (if (.body|length) > $limit then "excerpt" else "full" end),
    .body[:$limit]] | @tsv'
```

Check pagination and flag any sampling.

For a broad scout, pick a backup from the remaining titles. If both expanded openings are complete, spend the next two reads on their replies using the named-issue checks. A thread marked open can already report a solution. In that case check the backup before retrieving optional excerpts. Distinguish reported solutions from verified ones. Check clipped evidence before relying on it and keep any comparison based on excerpts provisional.

**For one proposal with distinctive public clues**, first append `in:title,body,comments TERMS` to the `is:issue` query below. Use a stable phrase, identifier or pair of input values without thousands separators. Leave proposed outcomes and new cutoffs out of the query. Check them against the actual replies even if the opening has no match. Cite decisive evidence. Broaden the search on a miss or partial match.

**For batches, broader checks and before opening an issue**, use this full index across both states. Replace the regex with source IDs and distinctive phrases from all proposals. Keep excerpts bounded and reserve a read for each candidate's replies.

```sh
gh api -X GET search/issues -f q='repo:the-omega-institute/trureturing-research is:issue' -F per_page=100 |
jq -r --arg re 'source_id|distinctive phrase' '
  {total_count,incomplete_results,returned:(.items|length)},
  (.items[] | ([.number,.state,.comments,.title] | @tsv),
   ((.body // "") | match($re;"i") as $m |
    .[([0,$m.offset-80]|max):($m.offset+$m.length+80)] | @json))'
```

Compare distinct issue numbers with `total_count` across pages. Search can lag. For incomplete results or before opening an issue, check live `issues?state=all&per_page=100` pages, filtering out PRs and printing the same compact index. Report coverage gaps.

Report which replies you read in full separately from those indexed by excerpt. For broader checks on long threads, filter each page by specific filenames, theorem names, links or distinctive phrases. Keep common words and recurring numbers out of the pattern.

```sh
jq -r --arg re 'exact_name|distinctive phrase' '
  .[] | ([.id,.user.login,.body[:72]] | @tsv),
  (.body | scan("https://github[.]com/[^/ ]+/[^/ ]+/blob/[0-9a-f]{40}/[^) >\\s]+")),
  (.html_url as $url | .body | split("\n\n")[] | select(test($re;"i")) | [$url,.] | @tsv)'
```

Never append all bodies to the index. Reserve reads for the pinned sources behind each distinct claim in the question. Follow up by comment ID for missing context, corrections and latest updates. Check assumptions before relying on excerpts. Flag unread pages and gaps in coverage.
