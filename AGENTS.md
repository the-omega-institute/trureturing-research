# Trureturing Research

For research, scouting or a follow-up on an existing issue, read [the repository research skill](skills/autonomous-research/SKILL.md). Start from the latest evidence in [Issues](https://github.com/the-omega-institute/trureturing-research/issues). Use this checkout as the working directory.

For example, ask the agent to compare two ways to advance an open issue and reproduce the strongest bound before suggesting a next test. A single round defaults to read-only. An ongoing goal can request further rounds and authorize public issue updates.

For an offline pilot with local computation, append the question and evidence to this prompt.

> Read skills/autonomous-research/SKILL.md. Use only the supplied statements and evidence. You may use local in-memory computation. No external lookups, setup, writes, builds or delegation. Before recommending a direction, run a small counterexample search where feasible. Give the command and observed output. If you cannot run it, say what remains unchecked. Avoid claims of novelty.

For an independent check of a scout's proposed step, give a fresh reader the assumptions, source credit and the step to test. Withhold the scout's verdict until the reviewer records a conclusion.

> Read skills/autonomous-research/SKILL.md. Check this step independently by hand using only the supplied facts. No external lookups, setup, writes, builds or delegation. Try to break the step at a boundary or when two choices coincide. If it fails, test a repair under the same assumptions. State what follows and what remains open. Avoid claims of novelty.

After the independent check, supply both accounts to the agent choosing the next experiment.

> Read skills/autonomous-research/SKILL.md. Compare the scout's examples with the independent reviewer's proposed next step. Replay any apparent counterexample under the exact hypotheses. Say what survives. For a replacement experiment, first show that its input passes the earlier tests.

Keep source attribution, permissions and verification status explicit. Research here does not start Lean4Human Auto or dispatch downstream work.
