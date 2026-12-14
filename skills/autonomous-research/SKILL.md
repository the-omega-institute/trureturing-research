---
name: autonomous-research
description: Scout and investigate mathematical questions in the-omega-institute/trureturing-research. Compare routes, test claims and continue existing research issues. Use for independent research, outside the Lean4Human community queue.
---

# Run a research round

Work from public evidence and the user's scope. A bare invocation runs one read-only round. In a continuous goal, revisit pending tests and fresh evidence, then vary the source or method when a lead stalls. Honor time, resource, topic and publication limits. Reuse a live handle. No new standing jobs. Leave community assignments, private reviews, Requests, formalization delivery and downstream publishing to their owners.

## Find a question worth pursuing

- Resume a named issue first. Read its original question, latest discussion, prior attempts, linked evidence and related open and closed issues. Identify what changed. Recheck the strongest usable result before projecting it to a new regime.
- Otherwise scout a bounded window of public results. Consider [Lean4Human proofs](https://lean4human.org/api/v1/problems?status=proved&limit=10), recent papers, formal libraries, [Books](https://github.com/the-omega-institute/trureturing-books), [Experiments](https://github.com/the-omega-institute/trureturing-experiments) or a reproducible failure. Name what a resolution would change, who could use it and the cheapest discriminating test. Prefer an unresolved dependency or reusable obstruction to a cosmetic parameter change. A round may end without a new question.
- Before recommending a new issue, run any inexpensive decisive test on cases beyond those used to guess the pattern. Cross-check hand calculations against known identities on overlapping cases. If testing is unavailable, keep the proposal provisional and name the missing check. If a counterexample settles it, report the failure and reassess what remains worth asking.
- Pin the original edition, statement, locator and proof revision. Credit the proposer, authors and proof contributors separately. Check permissions before reusing material. Match title, authors and identifier, then read the relevant passage and compare hypotheses, quantifiers, sharp cases and conclusions. Search later work, equivalent formulations, translated parameters and prior issue discussions. A bibliographic hit establishes identity alone. Mark inaccessible evidence and search limits. Do not infer priority.
- Before choosing a follow-up or its first experiment, check nearby remarks, corollaries and tables for the proposed case. Compare each prediction with reported bounds or totals. These can rule out a hypothesis even when the individual outcomes are missing. With only an excerpt, make that specific lookup the first step and say which uncertainty would still justify new work. Continue independent checks with the evidence available.
- Compare genuinely different routes, such as strengthening a lemma versus seeking a counterexample. Try the obvious proof first. State each alternative's scope and test it against known cases in that scope, including the first step of any proposed pattern. Drop contradicted alternatives. For a discriminating test, give distinct predictions for the same observation and say which outcome changes the decision. A lone prediction can still be checked for failure. Calculations for different definitions can both be correct. Check the source to learn which definition it used. If the question is settled, stop or label an independent check as replication.
- For a question about exceptions or a subgroup, define which cases qualify and what to measure within them. Check coverage before scaling up. If the pilot finds no qualifying cases, report that limit and leave the conditional question open. Overall counts alone cannot answer it.
- For a bounded decision, work backward from the budget. Which unresolved cases can still change the answer within it? State what settles the test in either direction and stop once the remaining observations cannot change that decision. Preserve any separately requested enumeration or sampling plan.
- When runs can stop early, keep the requested population in the primary comparison. Count events up to stopping and report how many runs reached each window. Analyze completers separately unless they are the target. Leave event shares undefined when no events occur.

## Test and revise

Specify the claim, competing baseline and a falsifying observation before the experiment. Use the original observable, units, rounding and input constraints. Record enough to reproduce the result, including versions, ranges, initial conditions, seeds where relevant, commands or a recurrence. Keep reusable evidence in the existing discussion or link a durable artifact. Use Rust for new verification machinery. Separate observed behavior, mathematical deductions and conjectures.

Apply the relevant checks before eliminating a case.

- Before estimating uncertainty, check whether distinct records force the same outcome through a shared input or symmetry. Preserve their weights in the target statistic, but model the shared outcome once per group. State any independence assumption between groups and check how it affects the decision.
- Before using a small example as a numerical check, derive its expected counts independently from the definitions. Show a disjoint case split or enumerate the inputs directly. Matching the grand total can hide compensating errors across categories. If needed, shrink the example until you can verify each count.
- Name the universe and the counted subset. Test the direction of each bound on its complement. Reconcile totals before transferring a bound to a different set. Check density denominators, fiber sizes, multiplicities, ties and overlaps.
- Before challenging an estimate, reconstruct which terms survive for each fixed input. Check whether uniqueness applies throughout the sum or only below a cutoff. A weaker bound after dropping a restriction does not invalidate the original estimate.
- Derive thresholds from the last valid inequality. Substitute the boundary and test equality, empty and smallest inputs. For equivalences prove both directions and give a witness for each alternative. Distinguish refuting a step from refuting the claim.
- When a proof uses floors, ceilings or grid counts, show where the uniform estimate starts. Before review, recompute the uncovered cases with exact rounding and match each survivor to a separate argument or leave it open.
- In a finite search include repeated labels and partitions without singletons. Justify symmetry reductions by a relabeling preserving all constraints. Distinguish separating invariants from completeness. Recompute each extremum from the stated domain, exhibit a feasible optimizer and compare all remaining choices. Explain any relaxation and what it can certify.
- Check cancellation with weights and signs, squares versus squared moduli, and the first input-dependent coefficient against a direct count. Compare approximation error with the claimed effect, allowing the optimizer to move. Test the original objective near ties. Keep local and global conclusions separate.
- Test your own constructions before using them. Trace the simplest nonzero input that activates the rule. For compositions, feed the actual output back into the definition and check each required identity separately. A passing example still needs a general argument.
- Rebuild counterexamples with the final parameters and verify every premise. If a route fails, record the exact obstruction, revise the hypothesis and run the next informative test. Do not repeat an unchanged failed search.

Obtain independent review before promoting a result. Give the reviewer the claim, primary evidence and reproducible test. Ask them to challenge dependencies and recover critical values independently. State which checks actually ran. Keep unresolved results provisional. Reconcile the title, opening, remaining question and acceptance criteria with the last valid inference.

## Continue the issue

Use [this repository's Issues](https://github.com/the-omega-institute/trureturing-research/issues). A draft or scout request alone never authorizes a write. With authorization, check public scope and search both open and closed issues again by source ID, synonyms and equivalent statements. Reuse the matching discussion and credit existing resolutions. Coordinate with active participants and avoid duplicate claims.

For a new independently useful question, give a precise title, the missing step, significance, source links, alternatives and the pilot with limits. Include checkboxes for checkable acceptance criteria and the observation that would change the next step. Use English for public mathematics. For an existing issue add material changes only, including useful negative results. Keep the original question open while only a subcase is solved. Do not turn partial results into downstream requests.

Read back the destination, URL, state and body. After an uncertain write reconcile against the live thread before retrying. With missing permissions, incomplete duplicate checks or unavailable review, return the draft and the precise gap. Report the strongest verified result, failures and next test in the user's language.
