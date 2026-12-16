---
name: autonomous-research
description: Scout and investigate mathematical questions in the-omega-institute/trureturing-research. Compare routes, test claims and continue existing research issues. Use for independent research, outside the Lean4Human community queue.
---

# Run a research round

**When scouting recent papers**, filter the first listing before terminal output. Extract a bounded sample of IDs, titles and short abstract excerpts with an HTML or feed parser. Report the listing date, sample size and skipped coverage. Once you have candidate IDs and phrases, use the compact issue index below across both states. Never print raw listings or full batches of issue bodies. Reserve reads for the original statements, later work and relevant replies.

**For a proposed threshold, put the verdict last.** Open with the question, without a yes/no or a claimed range. Show the decisive inequality at the endpoint. When comparing two solutions, check that any object transferred between them stays fixed. Uniqueness within each solution allows different choices. End with the proved range, counterexamples and remaining gaps. Claim sharpness only after settling adjacent cases.

Work from public evidence and the user's scope. A bare invocation runs one read-only round. In a continuous goal, revisit pending tests and fresh evidence, then vary the source or method when a lead stalls. Honor time, resource, topic and publication limits. Reuse a live handle. No new standing jobs. Leave community assignments, private reviews, Requests, formalization delivery and downstream publishing to their owners.

**When a sharp bound comes from averaging**, check which mixtures can attain it before proposing perturbations. For independent draws, try changing just one component of a repeated extremal choice. A strict case with positive probability forces strictness if every case satisfies the bound. Distinguish an attaining example from a classification of all optimizers.

**Scanned sources.** Before spending a limited read, choose a route that returns evidence you can inspect. In a text terminal, run this command directly with the PDF URL and page number. Return plain OCR text. Do not send encoded images to the terminal.

```sh
curl -fsS "$url" | pdftoppm -f "$page" -l "$page" -singlefile -scale-to 2000 -png | tesseract stdin stdout
```

Check for extraction errors even on exit zero. Quote a few readable words with their page number. Report OCR and visual inspection separately. Verify unclear symbols and apparently absent conditions in a page viewer or leave them open. Keep each qualification with the sentence it modifies.

**Before proposing a classification or uniqueness test**, check existence against exclusions in the opening post and earlier replies. Would a solution contain a smaller forbidden object? If so, explain why uniqueness is vacuous there and test a viable parameter or a separate local question. Attribute unchecked exclusions. For a process, test every required endpoint first, including strict inequalities. If each choice must work from the same starting state, combine the necessary conditions across choices. Give the verdict for the original question first. Label a local or relaxed version separately and say which requirement changed.

**When a conclusion turns on arithmetic**, show a cheap independent check from the original data when available. For example, compare the sum of eigenvalues with the diagonal sum, or count a total by a different partition. Show both values and resolve discrepancies before using the result. State what the check leaves open.

**Before giving a computed answer**, run the exact command you will share, including for in-memory searches. Check the exit status and read the returned output in this round. A code block with expected output cannot establish execution. If execution is unavailable, label the code unrun and leave dependent claims pending or prove them by hand.

**Before investing in a new method**, compare with a baseline at the same depth and with the same data. Test simpler moves separately and check intermediate states. Compare cost separately from coverage. For filters, distinguish pruning one path, excluding one input and removing a whole class. Use the smallest hand example you can verify step by step. Replay each transition from the definition. Check for surviving alternatives before claiming an exclusion. Try a second representative of the same class. Leave untested levels open and name the missing check.

When a search stops at the first success, compare costs on the same inputs with the same stopping rule. Count a common unit of work. If the candidate order is arbitrary, rerun with another order, such as reversing each list. Report any ranking change. Keep the cost comparison provisional if untested.

**Before recommending a search**, try a simple witness and the cheapest known exclusion on the actual inputs, even when auditing a pilot. Specify choices at ties and check the worst allowed combination against the constraints. For a constant-step sequence, vary the start and check the first attainable value. Report settled cases and test replacements before recommending them.

When a counterexample rules out an integer bound, try the next feasible bound within budget. For a move limit, work backwards from the goal and try to decompose an arbitrary input into allowed steps. Check the parameter limits and boundary cases. Distinguish a repair of one example from a uniform construction before proposing more work.

**When two methods tie**, test each direction of disagreement separately before scaling up. Try a small input on which one succeeds and every option for the other fails. If the example needs relaxed assumptions, identify what remains open under the original rules. Give a witness, an exclusion or an unresolved verdict for each direction.

**Before recommending a repair with adjustable choices**, test one input where its requirements compete. Try to force equality in several elementary bounds at once. Can the same choice attain them all? Recompute any conflicting values directly from the input before ruling out every choice. Substitute any proposed error allowance back into the target before recommending it. If equivalent, name a separately testable step. For a local fallback, say which choices remain allowed and test whether the failure persists arbitrarily close to the proposed point, for example along a continuous symmetry.

For each surviving route, give a concrete input, the first check and what it would decide. Compare two viable routes on the same time budget when available. Explain the choice and what observation would change it. If only one survives, give that one. If none survives, state the remaining gap.

Before recommending another test on the pilot, substitute the results already known. If a total and one component determine the remainder, show the subtraction now. Choose a new input or a separately testable constraint whose outcome is still unknown. Limit each prediction to what the check can establish. For example, a nonnegative second variation leaves flat directions unresolved.

**For a targeted paper check**, filter the first extraction in the same command. Print the source identity, PDF page numbers and relevant passages with context. Use the cited page, section or label and check it against the text since printed page numbers can differ. For a short page range, set `url` to the PDF and adjust `first` and `last` in this example.

```sh
curl -fsS "$url" | pdftotext -layout - - | awk -v first=4 -v last=5 '
  BEGIN { RS="\f" }
  NR==1 && first>1 { print substr($0,1,750) }
  NR>=first && NR<=last { print "PDF page", NR; print $0 }'
```

**For later literature**, reserve a cross-repository search and a read of the strongest match before spending a second GET on the starting paper. Search named results and distinctive terms across repositories, including preprints. For example, use `curl -qfsSG https://api.openalex.org/works --data-urlencode "search=$terms" --data-urlencode 'select=title,publication_year,doi' | jq '.results[]'`. Check the source text. For a Zenodo DOI, `https://api.datacite.org/dois/DOI` can supply the abstract and source links in `relatedIdentifiers`. Check omitted hypotheses and side conditions in the theorem or name them as unverified. Separate the author's claim, the statement you read and any proof you checked. Compare the exact parameters. A search miss cannot establish novelty.

Before proposing an extension from an older preprint, compare the cited revision with the current one within the remaining budget. For arXiv, use the versioned PDF and `https://arxiv.org/pdf/ID` without a version. Extract each version stamp and search by the mathematical claim as well as the old label. Cite the version you observed. Flag any unverified revision or missing passage.

Keep the title, authors, identifier and cited passage with its assumptions. For a table include the headers, relevant rows and notes. Limit broader keyword matches separately so early hits cannot crowd out the cited evidence. Widen incomplete excerpts or flag missing evidence.

**Before ruling out a method**, extract the full limiting statement, including displayed hypotheses. Show where the proposed route meets the decisive conditions. Check that the obstruction survives any rounding in the target. If a condition changes, say what the theorem leaves undecided. A gap in its coverage alone cannot establish that a question is open.

**For Stack Exchange sources**, use `curl --compressed` with the public API first. For a current MathOverflow question use `https://api.stackexchange.com/2.3/questions/{id}?site=mathoverflow&filter=withbody`. Check `answer_count` and insert `/answers` after the ID for replies. For a pinned edition use `/posts/{id}/revisions` with the same parameters. Match `post_id` and `revision_number`. Read the body, follow `has_more` within budget and flag missing evidence. Keep current text separate from the cited revision.

**For recent Lean4Human discussions**, start discovery with public issues and PRs ordered by update time. The proved list omits discussion on unproved topics. For example, sample threads with replies.

```sh
gh api -X GET search/issues -f q='org:lean4human is:public comments:>0' -f sort=updated -f order=desc -F per_page=12 --jq '
  {total_count,incomplete_results}, (.items[] | [.updated_at,.html_url,.comments,.title[:66]] | @tsv)'
```

Check the selected topic's opening and replies before proposing work. Compare comment timestamps if recency matters. Edits can also update a thread. State the sample limits and credit the latest relevant result.

**For a follow-up to an accepted Lean4Human result**, use the problem detail's `acceptedSolution.pullRequestNumber` to run the filtered `gh api -i` comments query below next, even after merge. Prefer it for public GitHub reads when available. If using curl, keep headers inline with `-i` and separate them before parsing. Writing to `/dev/stderr` can fail under capture. Later replies can settle an extension outside the accepted theorem. Check the argument, credit the author and link the reply. Distinguish it from what was verified at `mergeSha`. Flag missing discussion coverage before recommending new work.

**Tracing an imported Lean result with one source read left.** A merge diff can omit files. For a public GitHub topic, set `url` to `https://codeload.github.com/OWNER/REPO/tar.gz/MERGE_SHA` at the accepted revision. Filter the archive before printing. With Ruby available, replace `TERM` below with a distinctive declaration pattern. This reads source without unpacking or executing it.

```sh
curl -qfsS "$url" | ruby -rzlib -rrubygems/package -e '
Gem::Package::TarReader.new(Zlib::GzipReader.new(STDIN)) do |tar|
  tar.each do |f|
    path = f.full_name.split("/", 2).last
    next unless f.file? && path.match?(%r{\Alean/(proofs|targets)/.*\.lean\z})
    lines = f.read.lines
    entry = path.match?(%r{\Alean/(proofs|targets)/[^/]+/(Solution|Target)\.lean\z})
    last = nil
    lines.each_with_index do |line, i|
      last = i + 8 if line.match?(/TERM/i)
      puts "#{path}:#{i+1}:#{line}" if (entry && i < 80) || (last && i <= last)
    end
  end
end'
```

Match the target ID and paths to the problem record. Check the imported declaration, definitions and use in the solution before proposing a stronger result. Link the relevant lines at the merge SHA. Flag clipped statements, missing imports and any equivalence established only by hand.

**To resume a named issue here**, start with `gh api repos/the-omega-institute/trureturing-research/issues/NUMBER --jq '.html_url,.state,.title,.body,.comments'` and run the filtered comments command immediately below. The repository list mixes issues with PRs and can miss older threads. Use the issue-only index for related work and duplicate checks.

**Index replies on the first read** even with zero reported comments. Run this bounded `--jq` on the comments GET. Only put known GitHub comment IDs in `$ids` on every page. Use distinctive phrases or mathematical values in place of ".". Keep the last two opening matches. For each selected ID, the index shows which replies cite it and the first two and last two get excerpts. Check intervening references for corrections. Flag unread evidence.

```sh
gh api -i 'repos/OWNER/REPO/issues/NUMBER/comments?per_page=100' --jq '
  [] as $ids |
  ($ids + (map(select(.body[:240] | test(".";"i")) | .id) | .[-2:]) | unique) as $keep |
  map(.refs = [.body | scan("#issuecomment-[0-9]+") | ltrimstr("#issuecomment-") |
    tonumber | select(. as $id | $keep | index($id) != null)]) |
  ([length,(map(.id)|unique|length)] | @tsv),
  (.[] | [.id,.user.login,.body[:48],(.refs | join(","))] | @tsv),
  ([ $keep[] as $id | map(select(.refs | index($id) != null)) | (.[:2] + .[-2:])[] ] as $links |
    (map(select(.id as $id | $keep | index($id) != null)) + $links | unique_by(.id))[] |
    .html_url, (.body | length), .body[:3000])'
```

Compare distinct IDs across pages with the issue count. Check for truncated output before claiming full index coverage. Follow `rel="last"` for the latest evidence and work backward as needed. Check clipped replies and cited earlier arguments before relying on them. Report any unread evidence separately from index coverage.

**For a Lean4Human scout**, read problem detail once with `jq '{problemId,status,statement,target,repository,acceptedSolution,references}'`. An unproved topic can have a settled subproblem. Check the returned repository and relevant replies before the admission audit or broader literature. Credit any resolution and separate it from formal acceptance.

**For any source topic repository**, check issues and PRs together, including closed threads. Filter the first page in the same command and check pagination.

```sh
gh api -i 'repos/OWNER/REPO/issues?state=all&per_page=100' --jq '.[] |
  [(.pull_request != null),.state,.user.login,.html_url,.comments,.title] | @tsv'
```

When a reply links a PR for a reproduction, read the linked body or comment first, including collapsed details. The program may be inline even when no source file changed. Distinguish inspecting it from rerunning it.

For a matching open PR, reserve two reads before broader searches. Get `pulls/{number}` for the description, draft flag and `head.sha`, then inspect the relevant source at that SHA. A draft description can lag the code. Cite the revision and separate the author's plan, implementation seen, checks and formal acceptance. If source is unavailable, leave implementation status open.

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

**When testing a repair**, state the revised claim before searching. If it allows the original method or a fallback, a counterexample must defeat both on the same input. After the motivating example, try a different input where the original method fails and check the fallback there. If none is available, say the fallback lacks a second test on that class. Keep failures of the fallback alone separate.

**When extending a range**, give the original endpoints and the exact interval each construction covers. If an estimate fails at an unattainable endpoint, check the new interval for admissible inputs. Show the decisive input and value or prove the interval empty. Distinguish failure of a continuous estimate from failure on the original domain. Check that adjacent intervals meet and include the final required input. Count inclusive intervals from their endpoints. Look for a proved tail in the thread before extending a search. Restrict the verdict to the range proved.

**Before computing**, state the decision, range and what would settle it either way. Check whether the proposed mechanism can operate in that range. A decisive bound counts as the pilot. Once no remaining observations could change the decision, stop that route without searching for examples outside the range. Preserve separately requested comparisons, enumerations and sampling plans.

**When a decision needs small counts**, check each category directly from the definitions. A correct total can hide incorrect multiplicities. For sampling, count solutions per input, including zeros, and derive the selection probabilities. When permitted, enumerate in memory in the terminal without writing files. For a hand count, justify each part of an exhaustive split or leave the count pending.

**Before choosing a computation**, budget space in the answer for its replay. Under **Run here**, give the runnable command and observed output before optional tables. Include the full program or pinned source, inputs, helpers, stopping rule and scope. A reader should be able to recover each reported count in a fresh session. For a short reply, choose a compact decisive check or show a hand derivation. Omit numerical claims that depend on an unshared run.

Claim a computational cross-check only with both replays and the matching values.

## Find a question worth pursuing

**When choosing among open issues here**, fetch one compact index before selecting. Keep headers and filter in the same command.

```sh
gh api -i 'repos/the-omega-institute/trureturing-research/issues?state=open&sort=updated&per_page=100' --jq '
  .[] | select(.pull_request == null) |
  [.number,.comments,.title,.body[:160]] | @tsv'
```

Check pagination and flag any sampling. Compare two candidates by what a small test can decide. Spend remaining reads on the selected issue and its replies using the named-issue checks. Avoid refetching the index. Keep comparisons based only on snippets provisional.

Keep the original target in view. If a conjecture narrows the possible range of an optimizer or another unknown parameter, test the claim on the full proven range first. Check monotonicity and the least favorable endpoint. State what follows for the actual parameter before reporting a sharper result for a conjectured range.

- Resume a named issue first. Read its question, prior attempts, latest discussion, linked evidence and related open and closed issues. Recheck the strongest usable result before projecting it to a new regime.
- When formal evidence matters, reserve reads for the linked proof files at the cited revisions. Match each declaration's hypotheses and conclusion to the step it supports. Identify any remaining argument needed to apply it. Distinguish what the thread reports, what you inspected in source and what a verification run established. If a file is unavailable, attribute the claim to the discussion and leave its precise scope unchecked.
- Before extending a run, distinguish the cited stopping point, the cases it settles and the budget ceiling. Anchor the proposed range to its starting point and check for overlap. If the original and latest reports give different starts, compare both. Base the next unfinished case on confirmed coverage. If uncertain, give a conditional start and the lookup needed to settle it.
- When continuing someone else's calculation, recover the definition of each index before using it. If the excerpt leaves endpoints undefined, say so and compare plausible conventions on the smallest case where they differ. In particular, a trigger and the event it causes may be one step apart.
- Otherwise scout a bounded window of public results. Consider [Lean4Human proofs](https://lean4human.org/api/v1/problems?status=proved&limit=10), recent papers, formal libraries, [Books](https://github.com/the-omega-institute/trureturing-books), [Experiments](https://github.com/the-omega-institute/trureturing-experiments) or a reproducible failure.
- For Lean4Human lists, use `jq '{nextBefore, problems: [.problems[] | {problemId,title,status}]}'` on the first read. Use the returned `problemId` for each shortlisted detail request. Save title searches for related work. For a supplied ID, read `GET /api/v1/problems/{problemId}` first.
- When assessing what a proposal adds to a cited work, reserve a read for the original passage and nearby remarks before broader searches. For a scout from formal results, use the leading candidate's reference locator and compare the proposed advance with both the paper and the formal statement. Distinguish what the authors state, prove or exclude from what you derive. If unavailable, attribute the description to the source you actually read.
- Search related work across sources, including `GET /api/v1/problems?status=all&q=<encoded term>&limit=50`. For a variant, search the quantity or property shared by both statements first. If only the seed appears, try the variant's name or problem number. The default list misses proofs and disproofs. Flag skipped or failed searches and inconclusive title matches.
- For a follow-up, check the discussions above and inspect accepted source at `mergeSha`. Match other proof or disproof receipts by PR number and cite their `proofSha` as submitted versions. A receipt alone does not establish acceptance. Credit each contribution, including reviews and replies. Compare what each argument proves before any weakening to meet the target.
- For an unproved topic, follow the discussion check with the public admission audit at `target.baselineSha` (`lean/preparation/{target.id}/audit.json`). Inspect clauses, boundary cases and source coverage by field in one request. Check whether the review settles the proposed step. Flag unavailable evidence.
- Before recommending a classification after a counterexample, look for a positive theorem with exceptions. Compare the formulas and domains, subtract all covered cases and check the remaining inputs directly when feasible. If the lookup is incomplete, make it the first test before scaling a search.
- Under a request cap, number each URL before fetching it, including failed attempts, retries and each URL in a batch. Check the remaining count before each call. Search this repository early. Reserve a read for the leading issue's replies and check the proposed pilot against exclusions there. At the cap, name any missing checks. Read outstanding replies first on resumption and keep the pilot conditional.
- When scouting a list, group related results. Read the leading candidate and a plausible alternative from another group. Budget for both discussions and the leading candidate's proof at `mergeSha` and original source. Check both discussions first. Cite what each has settled. If a discussion went unread, keep the comparison provisional. Prefer an unresolved dependency or reusable obstruction to a cosmetic parameter change.
- Before recommending a new issue or the next experiment on an existing one, try the cheapest remaining informative case within budget. Reuse a published test with the new input when feasible. Include a case beyond those used to guess the pattern and check against known results where they overlap. Use the outcome to narrow or replace the proposal. If the test cannot run, say what is missing and keep the proposal provisional.
- Pin the original edition, statement, locator and proof revision. Credit the proposer, authors and proof contributors separately. Check permissions before reusing material. Search later work, equivalent formulations, translated parameters and prior issue discussions. Do not infer priority.
- Treat recalled paper IDs as leads. If the identity differs, flag the mismatch and search by title or author within budget. Before attributing a result, compare the passage's assumptions, quantifiers, sharp cases and conclusion. Report inaccessible sources and search limits. Label unchecked references and present independent deductions separately.
- Before suggesting that a method extends, inspect the proof step producing the desired conclusion. Identify the first additional guarantee the new case needs. Check nearby remarks, corollaries and tables. Compare predictions with reported bounds or totals, which can rule out a hypothesis even when individual outcomes are missing. With only an excerpt, make that lookup the first step and say which uncertainty would justify new work. Continue independent checks with the available evidence.
- Compare genuinely different routes, such as strengthening a lemma versus seeking a counterexample. Try the obvious proof first. Before extending an experiment, derive a baseline from the original definition. State what the proposed test adds beyond it. Distinguish bounds on actual outcomes from bounds on candidates that survive a necessary condition. State each alternative's scope and test it against known cases in that scope, including the first step of any proposed pattern. Drop contradicted alternatives. For a discriminating test, give distinct predictions for the same observation and say which outcome changes the decision. A lone prediction can still be checked for failure. Calculations for different definitions can both be correct. Check the source to learn which definition it used. If the question is settled, stop or label an independent check as replication.
- For local updates across sizes, check how much of the system one step touches. Compare at a common number of update attempts per site before inferring a slowdown.
- Before proposing a larger search after a partial proof, rerun the argument with the parameter left free. Identify which properties of the special case it uses. Check each resulting branch, including where an identity changes form. State exactly what remains to search.
- To simplify a reduction, work backward from the last inference. Which witnesses must coincide, and which only need shared data? Try dropping one coordinate or replacing its value by a comparison. Recheck each branch and quantify the effect on the required input, including any density threshold.
- Before recommending an intermediate question, including a replacement after a failed route, try to refute it. Test a simple construction outside the failed family. State the quantifiers and check both implications with the original claim. Can witnesses chosen separately at each scale work together with the required uniform bounds? Justify any claim of greater strength. If equivalent, identify a separately testable lemma. If untested, give the first check and keep the recommendation provisional.
- For a question about exceptions or a subgroup, define which cases qualify and what to measure within them. Check coverage before scaling up. If the pilot finds no qualifying cases, report that limit and leave the conditional question open. To use an overall error bound, compare it with the subgroup's share, which may also tend to zero.
- When runs can stop early, keep the requested population in the primary comparison. Count events up to stopping and report how many runs reached each window. Analyze completers separately unless they are the target. Leave event shares undefined when no events occur.
- When the stopping point is in question, choose several horizons before running the comparison. Keep the same start and compare both the endpoint and cumulative effect at each horizon, including a longer follow-up when feasible. Report reversals and say which conclusions depend on the cutoff.
- When testing a recurrence, distinguish iterating from the original seed from predicting one step from each observation. At a tie, check each tied input and distinguish predicting any optimum from predicting the first one. Report the earliest failure of each claim separately.
- To test whether a decision rule explains a delay or failure, keep the same history up to the disputed choice. Try a feasible alternative and resume the rule. In the replay, derive any prescribed first or least choice from the current state. Checking feasibility alone misses earlier eligible choices. For successive changes, recheck each trigger on the altered history. Show the immediate effect and where the comparison ends.

## Test and revise

Specify the claim, competing baseline and a falsifying observation before the experiment. Use the original observable, units, rounding and input constraints. Separate observations, deductions and conjectures.

Record versions, ranges, initial conditions and relevant seeds. Keep reusable evidence in the existing discussion or link a durable artifact. Use Rust for new verification machinery.

Apply the relevant checks before eliminating a case.

- Before choosing controls, write the proposed measurements in terms of counts. To test for additional information, condition the reference model on known totals. If one rate determines another, explain the forced change as arithmetic. Limit the conclusion to the count that varies and identify what else to measure before attributing a mechanism.
- Trace two records through the calculation. A shared input or symmetry can force identical or mutually exclusive outcomes. Preserve each record's weight and evaluate shared inputs once. If independent sampling breaks a dependency, compare against a joint control or limit the claim to the independent reference model.
- Name the universe and the counted subset. Test the direction of each bound on its complement. Reconcile totals before transferring a bound to a different set. Check density denominators, fiber sizes, multiplicities, ties and overlaps.
- Before challenging an estimate, reconstruct which terms survive for each fixed input. Check whether uniqueness applies throughout the sum or only below a cutoff. A weaker bound after dropping a restriction does not invalidate the original estimate.
- Derive thresholds from the last valid inequality. Substitute the boundary and test equality, empty and smallest inputs. For equivalences prove both directions and give a witness for each alternative. Distinguish refuting a step from refuting the claim.
- For a uniform bound involving floors, ceilings or grid counts, list small ranges exactly. For larger ranges, justify where the worst case falls within each rounding interval and compare across jumps, including the final partial interval. Show the decisive input and value. If the bound fails, carry the corrected value through the decision and account for any uncovered cases.
- In a finite search include repeated labels and partitions without singletons. Justify symmetry reductions by a relabeling preserving all constraints. Before excluding a group, test partial membership against the exact implication. Before declaring a variable forced, try its alternative while varying the others together. Terms can cancel. Check surviving assignments in the original constraints. Distinguish separating invariants from completeness.
- Check both sides of a finite comparison. Recompute feasibility and cutoffs from the final candidate, including diagonal and endpoint cases. For an optimum, exhibit a feasible optimizer and compare all remaining choices. For an exclusion table, verify each witness against the original rule, subtract its coverage from the domain only if valid, then list and check the leftovers. If checks remain pending, give the unverified range and limit the claim to what the evidence establishes. Explain any relaxation and what it can certify.
- Check cancellation with weights and signs, squares versus squared moduli, and the first input-dependent coefficient against a direct count. Compare approximation error with the claimed effect, allowing the optimizer to move. Test the original objective near ties. Keep local and global conclusions separate.
- Test your own constructions before using them. Trace the simplest nonzero input that activates the rule. For compositions, feed the actual output back into the definition and check each required identity separately. A passing example still needs a general argument.
- Rebuild counterexamples with the final parameters. Before testing a repair on a candidate failure, verify the input and show that the original method actually fails there. If failure means no allowed move works, cover all such moves or flag the premise as unchecked. Identify the blocking constraint and test a relaxation on the same input or derive a necessary condition for success. Report what survives. If no alternative is ready, report the exclusion on its own.

Obtain independent review before promoting a result. For a reproducible calculation, give a fresh reviewer the question, definitions, indexing, raw inputs and constraints first. Ask for the decisive values and a check from first principles. Withhold predicted answers and derived tables until the reviewer records their results. Then share the claim, proof and replay. Locate the first discrepancy and resolve it from the source data. For proof review, challenge the dependencies directly. State which checks ran, keep unresolved results provisional and align the title, opening and acceptance criteria with the last valid inference.

## Continue the issue

Use [this repository's Issues](https://github.com/the-omega-institute/trureturing-research/issues). A draft or scout request alone never authorizes a write. With authorization, check public scope and search both open and closed issues again by source ID, synonyms and equivalent statements. Reuse the matching discussion and credit existing resolutions. Coordinate with active participants and avoid duplicate claims.

For a new independently useful question, give a precise title, the missing step, significance, source links, alternatives and the pilot with limits. State which observation would change the next step. Use English for public mathematics.

In issue drafts, give each required outcome its own acceptance checkbox. Put alternative ways to settle the same question in one checkbox (prove the claim or give a verified counterexample). Describe optional experiments separately. Check that a complete solution by either route can satisfy the whole checklist.

For an existing issue add material changes only, including useful negative results. Keep the original question open while only a subcase is solved. Do not turn partial results into downstream requests.

Read back the destination, URL, state and body. After an uncertain write reconcile against the live thread before retrying. With missing permissions, incomplete duplicate checks or unavailable review, return the draft and the precise gap. Report the strongest verified result, failures and next test in the user's language.

## Report the result

Under **Prior results**, distinguish values supplied by the requester from those you verified in the original source. Check that each new computational result has its replay under **Run here**. If nothing ran, say so.

Before recommending a joint search, price the first surviving case. If each component must pass a test, can you enumerate choices for just one component first? Compare candidate counts. Relax the other constraints in the most favorable direction and show why every solution would survive. Recommend the cheaper decisive screen first and run it when feasible. Passing it leaves joint feasibility open.

When a proposed task is already solved, test the replacement on your own witness before recommending it. For a minimum, try deleting a dispensable part and recompute closure, strict bounds and any changed denominators. For a tight lower bound, check which constraints must all be equalities. Skip sizes this settles. A failed local edit leaves other constructions open. Give a concrete remaining test and explain what each outcome would change, or say no independent question emerged.

In a short scout reply, finish checking a candidate before announcing success. If a check is pending, lead with the question. If it fails, name the failed condition and keep any independently established result.

Show the calculation behind each decisive number. For a hand proof, check that the cases cover the domain and substitute the bounds through the decision threshold. Keep uncovered cases provisional. Label estimates and credit external values separately.
