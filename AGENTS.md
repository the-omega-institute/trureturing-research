# Trureturing Research

For research, scouting or a follow-up on an existing issue, read [the repository research skill](skills/autonomous-research/SKILL.md). Start from the latest evidence in [Issues](https://github.com/the-omega-institute/trureturing-research/issues). Use this checkout as the working directory.

For example, ask the agent to compare two ways to advance an open issue and reproduce the strongest bound before suggesting a next test. A single round defaults to read-only. An ongoing goal can request further rounds and authorize public issue updates.

For an offline pilot with local computation, append the question and evidence to this prompt.

> Read skills/autonomous-research/SKILL.md. Use only the supplied statements and evidence. You may use local in-memory computation. No external lookups, setup, writes, builds or delegation. Before recommending a direction, run a small counterexample search where feasible. Give the command and observed output. If you cannot run it, say what remains unchecked. Avoid claims of novelty.

For an independent check of a scout's proposed step, give a fresh reader the assumptions, source credit and the step to test. Leave out the scout's verdict and compare the two arguments afterwards.

> Read skills/autonomous-research/SKILL.md. Check this step independently by hand using only the supplied facts. No external lookups, setup, writes, builds or delegation. Try to break the step at a boundary or when two choices coincide. If it fails, test a repair under the same assumptions. State what follows and what remains open. Avoid claims of novelty.

Keep source attribution, permissions and verification status explicit. In an authorized delivery goal, use the research skill to file reviewed results in trureturing-requests and verify the links before exploring extensions. Continue discovery on independent questions while those requests are open. Keep Lean4Human Auto, assignment and implementation separate.
