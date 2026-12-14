# Judged hill-climb (`/council`)

Use for subjective or aesthetic targets judged by `/council`: UI pages, shader renders, diagrams, visuals, or prose.

## Setup and sign-ins

- **Default target and budget:** 9/10 from every active judge in every category (and at or above any references), within ~8 rounds, unless the user sets another bar.
- **References (optional):** score reference artifacts (another page or render of ours, or real-world examples such as film stills for a shader) alongside ours under neutral names every round to expose judge drift.
- **Cost and sign-ins:** note the rough cost (at least one council per hill per round, plus cross-hill checks) and start any needed `/council` sign-ins right away while the user is present.

## Baseline, freezing, and log

- **Freeze the scoring prompt and scored artifact set:** context, wording rule, categories, reply shape, and which captures are scored stay identical every round. Only the neutral list of changes since the last capture updates.
- **Fixed points** may grow for intentional design choices or user taste — never just to quiet a declined finding, and a score jump on the round a fixed point is added is not real improvement. Any other change (including judge effort) starts a new baseline.
- **Noise floor:** score the unchanged baseline **twice** so you know the judge spread before reading any move.
- **State and log:** record target, budget, noise spread, references, fixed points, and current effort in `state.md`. Use these `decisions.tsv` columns (one row per hill per round):
  `round	hill	commit	effort	changes	lowest_by_judge	checks	verdict	note`

## Each round

- **Batch a round's agreed fixes together.** A council is expensive, so fix the round's clear findings together rather than one tiny change per round. If a round regresses a hill or category, undo the specific change that made it worse before building on it.
- **Check captures before judging:** confirm screenshots or renders show the round's commit, or scores belong to another commit and judges stop trusting the change list.
- **Weigh with `/council`'s *Weigh and act*.** Across several hills, run both per-hill reviews (catches details) and cross-hill reviews (catches inconsistency), fix shared issues once, and keep scoring hills already at target so shared edits cannot silently regress them.
- **Prototype structural forks:** for layout, shader-technique, or architectural choices — or when the problem is big — prototype competing options behind a temporary switch, capture them side by side for `/council`, build the winner cleanly, remove the switch, and record the choice as a fixed point.
- **Effort ramp:** start at `medium` (or `high` if already close to target) while wins are easy; step up rarely because changing effort starts a new baseline. A pass counts **only at `xhigh`**: confirm a lower-effort pass by scoring that commit at `xhigh` (score twice at `xhigh` if it sits right on the target or within the noise spread). If `xhigh` still flags issues, continue climbing from that `xhigh` score as the new baseline.
- **Keep the user in the loop without blocking:** after an improving round, show before and after side by side with a brief note on each change (small improvements are invisible without notes) and carry on; wait only on user choices. User taste beats the council and becomes a fixed point. Always note in the final report that a council pass is not the user's approval.

## Orchestration

- **One builder by default** (you, or one subagent you keep returning to). Styles, layouts, and shaders are tightly coupled, so one builder that compacts beats parallel workers split up front. Use parallel worktree implementers only for independent hills that share nothing.
- **Brief subagents to edit, commit, and report the commit SHA only** — repo instructions may otherwise start a colliding server or open a premature PR. Pull the commit in, run it, and inspect it yourself.
- **Send findings back to whoever built the change** so they fix the underlying pattern rather than one instance. Make tiny edits directly, and overlap judge waits with independent work.
