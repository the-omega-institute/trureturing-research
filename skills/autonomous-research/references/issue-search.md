# Find related issues

**When choosing among open issues here**, fetch one compact index before selecting. Keep headers and filter in the same command.

```sh
gh api -i 'repos/the-omega-institute/trureturing-research/issues?state=open&sort=updated&per_page=100' --jq '
  .[] | select(.pull_request == null) |
  [.number,.comments,.title,.body[:160]] | @tsv'
```

Check pagination and flag any sampling. Compare two candidates by what a small test can decide. Spend remaining reads on the selected issue and its replies using the named-issue checks. Avoid refetching the index. Keep comparisons based only on snippets provisional.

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
