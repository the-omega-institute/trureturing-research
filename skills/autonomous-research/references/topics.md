# Check topic discussions and proof sources

**Before attributing a result to a frozen Lean4Human target**, compare the SHA-256 of the exact source bytes with `target.digest` when supplied, even offline and even if the local statement agrees. For example, run `shasum -a 256 Target.lean` before filtering. On mismatch, check `target.sourcePath` at `target.baselineSha` within the allowed reads. If unresolved, report the discrepancy, limit the argument to the supplied version and leave the registered claim open. A digest match establishes byte identity only.

**For recent Lean4Human discussions**, start with public issues and PRs ordered by update time. The proved list omits unproved topics. For a named direction, keep the GitHub query broad and filter the first page locally before printing. Replace the pattern with distinctive stems that also match joined words in repository names. The discussion may use another language. For an undirected sample, omit the select step and request 12 rows.

```sh
gh api -X GET search/issues -f q='org:lean4human is:public comments:>0' -f sort=updated -f order=desc -F per_page=100 --jq '
  {total_count,incomplete_results,sampled:(.items|length)},
  (.items[] | select((.html_url + " " + .title + " " + (.body // "")) | test("stem1|stem2";"i")) |
   [.updated_at,.html_url,.comments,.title[:66]] | @tsv)'
```

Check the selected topic's opening and replies before proposing work. Compare comment timestamps if recency matters. Edits can also update a thread. State the sample limits and credit the latest relevant result.

- For Lean4Human lists, use `jq '{nextBefore, problems: [.problems[] | {problemId,title,status}]}'` on the first read. Use the returned `problemId` for each shortlisted detail request. Save title searches for related work. For a supplied ID, read `GET /api/v1/problems/{problemId}` first.

**For a Lean4Human scout**, when starting from a topic PR or issue URL, use the entire `L4H-...` repository name including its descriptive suffix as `problemId`. Read problem detail once with `jq '{problemId,status,statement,target,repository,acceptedSolution,inscription,references}'`. Match the returned ID before using the receipt. Match the inscription's verdict and PR number to the status and accepted PR before citing its tested commit and run. If absent or ambiguous, flag the gap. An unproved topic can have a settled subproblem. Check the returned repository and relevant replies before the admission audit or broader literature. Credit any resolution and separate it from formal acceptance.

**For any source topic repository**, check issues and PRs together, including closed threads. Filter the first page in the same command and check pagination.

```sh
gh api -i 'repos/OWNER/REPO/issues?state=all&per_page=100' --jq '.[] |
  [(.pull_request != null),.state,.user.login,.html_url,.comments,.title] | @tsv'
```

When a reply links a PR for a reproduction, read the linked body or comment first, including collapsed details. The program may be inline even when no source file changed. Distinguish inspecting it from rerunning it.

For a matching open PR, reserve two reads before broader searches. Get `pulls/{number}` for the description, draft flag and `head.sha`, then inspect the relevant source at that SHA. A draft description can lag the code. Cite the revision and separate the author's plan, implementation seen, checks and formal acceptance. If source is unavailable, leave implementation status open.

**For a follow-up to an accepted Lean4Human result**, use the problem detail's `acceptedSolution.pullRequestNumber` to run the filtered `gh api -i` [comments query](../SKILL.md#resume-a-discussion) next, even after merge. Prefer it for public GitHub reads when available. If using curl, keep headers inline with `-i` and separate them before parsing. Writing to `/dev/stderr` can fail under capture. Later replies can settle an extension outside the accepted theorem. Check the argument, credit the author and link the reply. Distinguish it from the source at `mergeSha` and the revision verified at `proofSha`. Flag missing discussion coverage before recommending new work.

- Search related work across sources, including `GET /api/v1/problems?status=all&q=<encoded term>&limit=50`. For a variant, search the quantity or property shared by both statements first. If only the seed appears, try the variant's name or problem number. The default list misses proofs and disproofs. Flag skipped or failed searches and inconclusive title matches.
- For a follow-up, check the discussions and inspect accepted source at `mergeSha`. Match other proof or disproof receipts by PR number and cite their `proofSha` as submitted versions. A receipt alone does not establish acceptance. Credit each contribution, including reviews and replies. Compare what each argument proves before any weakening to meet the target.
- For an unproved topic, follow the discussion check with the public admission audit at `target.baselineSha` (`lean/preparation/{target.id}/audit.json`). Inspect clauses, boundary cases and source coverage by field in one request. Check whether the review settles the proposed step. Flag unavailable evidence.

**Tracing an imported Lean result with one source read left.** A merge diff can omit files. For a public GitHub topic, set `url` to `https://codeload.github.com/OWNER/REPO/tar.gz/MERGE_SHA` at the accepted revision. Filter the archive before printing. With Ruby available, replace `TERM` below with a distinctive declaration pattern. This reads source without unpacking or executing it.

```sh
curl -qfsS "$url" | ruby -rdigest -rzlib -rrubygems/package -e '
Gem::Package::TarReader.new(Zlib::GzipReader.new(STDIN)) do |tar|
  tar.each do |f|
    path = f.full_name.split("/", 2).last
    next unless f.file? && path.match?(%r{\Alean/(proofs|targets)/.*\.lean\z})
    data = f.read.to_s
    if data.empty?
      warn "Empty file #{path}"
      next
    end
    entry = path.match?(%r{\Alean/(proofs|targets)/[^/]+/(Solution|Target)\.lean\z})
    puts "#{path} #{Digest::SHA256.hexdigest(data)}" if entry
    lines = data.lines
    last = nil
    lines.each_with_index do |line, i|
      last = i + 8 if line.match?(/TERM/i)
      puts "#{path}:#{i+1}:#{line}" if (entry && i < 80) || (last && i <= last)
    end
  end
end'
```

Match the target ID and paths to the problem record. Check the imported declaration, definitions and use in the solution before proposing a stronger result. Link the relevant lines at the merge SHA. Flag clipped statements, missing imports and any equivalence established only by hand.
