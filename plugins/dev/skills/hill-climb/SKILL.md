---
name: hill-climb
description: Improve something round by round against a fixed measure until it hits a target — either judged by a /council (UI, shaders, visuals, copy) or objective (latency, bundle size, query time). Use when asked to hill-climb, reach a target score, or drive a metric to a goal.
argument-hint: "[what to climb] [measure] [target]"
---

# /hill-climb

**Core rule: freeze the measure, inspect every change against the real artifact, and never build on a regression.** When the capture or command, data, and scoring stay fixed, a move past noise is real progress. Correctness and simplicity outrank the number: revert a win that breaks behaviour, and keep a simplification that holds the number.

## Pick the mode first

Read the matching mode guide before starting:
- **Judged climb** (`/council` scoring screenshots, shader renders, visuals, or prose): read [references/judged.md](references/judged.md).
- **Objective climb** (a repeatable command printing a number such as load time, bundle size, query time, or accuracy): read [references/objective.md](references/objective.md). *(ML research experiments with predictions and Runpod belong to `research:experiment` instead.)*

## 1. Agree the setup

In one short message, agree with the user on:
- **Hills:** one target or several (targets sharing code climb together because a fix to one can lift or regress the others).
- **Measure, target, and budget:** what is measured, the stop target, and the round budget (see the mode guide for defaults and cost/sign-ins).
- **Scope:** what may change (e.g. look, layout, reorganisation, or implementation). Never change what a feature does or remove a feature.
- **Public deploys:** check whether pushing this branch triggers a public deploy; if it puts the climb in front of users, ask first.

## 2. Baseline, freeze, and open the run folder

1. Vet and freeze the measure, and measure the noise floor as the mode guide says. A move inside the noise spread is not a move, and a pass within the spread must be re-scored.
2. Keep two files in the run folder (outside the repo so Claude judges never see them), and re-read both after compaction:
   - **`state.md`:** the fixed facts decisions and stopping depend on (hills, scope, target, budget, noise floor, plus the mode-specific state such as fixed points, references, and current judging effort, or the frozen command and baseline limiter).
   - **`decisions.tsv`:** an append-only log using the mode guide's columns, one row per round.
3. Push every round in case the container dies (resuming in a new container starts a new baseline).

## 3. Run the loop

Commit, measure, weigh, decide, change, inspect, log; repeat:
- **Verify every change yourself** against the real artifact and measure what can be measured instead of eyeballing.
- **Never build on a regression.** Undo what made things worse before moving on, and log every round in `decisions.tsv`.
- Follow the mode guide for how each round is planned, weighed, and orchestrated.

## 4. Stop and open the PR

Stop when:
- **Target met** on one commit with regression checks green (and every active judge run at `xhigh` on a judged climb).
- **Genuine plateau:** after several stagnant rounds, try a structural pivot or combine near-misses first; stop if rounds still stay inside noise.
- **Budget reached.**

Do not open a PR until the climb stops (pushing every round to an open PR churns CI). Review and open via `/pr-review` — if review fixes could affect the measure, re-measure HEAD or state which commit was measured. Add a `## Hill-climb` section to the PR description (kept through later edits) with each hill's lowest score from each judge per round (or objective medians and ranges), any reference scores, fixed points added, and anything declined to hold scope.

In your final report, state baseline vs. final against the target and what still holds it back if short of target (plus any mode-specific note).
