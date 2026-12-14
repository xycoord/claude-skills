# Objective hill-climb (measurable metric)

Use when a repeatable command prints a numeric metric: load time, latency, query time, bundle size, memory, throughput, or a fixed benchmark score.

## Setup, harness vetting, and log

- **Target:** agree on an explicit target number and direction before starting.
- **Production-like measurement:** run against a production build with production flags and realistic data sizes, not a dev server or toy fixture.
- **Anti-cheating counters:** make the command print an **error count** and a **work count** alongside the metric so fast failures, timeouts, or skipped work never look like speedups.
- **Baseline and noise floor:** confirm regression tests pass on baseline, then run the command at least 5 times (or alternating before/after) to establish the median and run-to-run range. A change inside the range is not a move.
- **State and log:** record target, budget, frozen command, noise range, and current limiter in `state.md`. Use these `decisions.tsv` columns (one row per attempt):
  `round	hill	commit	hypothesis	change	before	after	delta	checks	verdict	note`

## Each round

- **One hypothesis at a time, strict keep or revert.** Where measurement is cheap, test one change at a time so each win or regression is attributable. Accept only when the metric moves past noise and regression checks stay green; otherwise revert the attempt in full (a tweak that "might help" is not kept).
- **Profile before guessing:** ground each hypothesis in profiling or measurement (run profilers in an unreported run so profiler overhead does not distort timings), naming the specific mechanism you expect to move the number.
- **Performance mantras (when climbing speed, try cheapest first):**
  1. Skip work whose result nothing uses.
  2. Cache or avoid repeating work.
  3. Do less work per operation.
  4. Defer work off the critical path.
  5. Run work concurrently.
  6. Make the remaining work cheaper.

## Orchestration

- You own the frozen harness, `state.md`, `decisions.tsv`, and keep/revert calls.
- Brief subagents to edit, commit, and report the commit SHA only. When testing genuinely independent hypotheses, you may fan them out to parallel subagents in separate worktrees and measure each against the frozen harness.

## PR and report

Include the median, run count, range, and current limiter (what bounds further improvement) in both the `## Hill-climb` PR section and the final report.
