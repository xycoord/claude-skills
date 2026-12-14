---
name: pr-review
description: Get a feature branch ready to merge by running /code-review in rounds, fixing clear issues, briefing the driver on decisions, and opening a problem-first PR. Auto-run once PR-bound work is finished, or offer once per branch; defer to a repo's own pr-review skill if present.
argument-hint: "[low|medium|high|xhigh|max]  (default high; medium for docs only)"
---

# /pr-review

**First:** check `<root>/.claude/skills/pr-review/SKILL.md`, where `<root>` is `git rev-parse --show-toplevel` in the branch's checkout (not where the session started). If it exists, invoke or follow that repo-local skill with `$ARGUMENTS` and stop reading this file.

Make the branch the most finished work Claude can produce alone — reviewed, fixed, proved, and described — so the driver spends their time only on decisions a person must make. Merging is always the person's job, never Claude's.

## Ready means

Call a PR ready to merge **only** when every condition below holds. Never say "ready, but…": anything short of this bar is either fixed or stated plainly as what still blocks readiness.

- **Every change in the diff is proved.** Logic has a test that fails without it where the repo has a test suite, or has been run directly (command, script, REPL) with the method noted in the PR. Adding a test framework is a Decide, not a Fix. User-visible UI changes have been tried in a real browser (`verify` skill) with screenshots in the PR description. Docs or skill changes have been read through as their reader would. Anything unreachable after trying is named under **Not covered**.
- **The last review round found nothing left to fix.**
- **Every finding is fixed, or dropped with a reason** the driver can read and overrule.
- **No merge conflicts with `<base>`, and CI is green on HEAD** (where the repo has CI). Being behind `<base>` is fine unless GitHub marks the PR `behind` as a merge blocker.
- **The PR description is current** and problem-first.
- **No open decisions** for the driver, and no open owner questions unless the driver waived waiting.

## When it runs and setup

- **Auto-run** once PR-bound work is done (the branch has a PR, the driver asked for one, or repo docs say changes go through PRs), before opening the PR or saying finished.
- **Otherwise offer once per branch** in one line (`"/dev:pr-review to review this and open a PR?"`), offering again only after new commits.
- **Skip silently** on the default branch, in a repo with no GitHub remote, mid-iteration, or on a release PR / merge-back between long-lived branches. Do not re-review a commit already covered by a close-out (if the driver typed `/pr-review` on it, say in one line that it is already covered).

Before Step 1, read the root `CLAUDE.md` (plus any area-specific `CLAUDE.md`) and `CONTRIBUTING` if present to find:

- **`<base>`:** the open PR's base if one exists; else what repo docs name; else the default branch via `git ls-remote --symref origin HEAD` (`origin/HEAD` is often absent in cloud clones). Never guess a `dev` branch just because it exists.
- **Checks:** the repo's pre-push or CI commands.
- **Named owners:** any written rule assigning an area or decision to a named person other than the driver (check driver's login via MCP `get_me` or `gh api user --jq .login`). Ignore `CODEOWNERS`.
- **House rules:** `.claude/pr-review-rules.md` if present. Follow its standing rules without asking again.
- **Effort:** use `$ARGUMENTS` if it is `low`, `medium`, `high`, `xhigh`, or `max`; else `medium` for docs/skills/wording-only branches, and `high` otherwise.

## 1. Prepare the branch

1. On `<base>` or the default branch: stop, there is no feature branch to review.
2. Tracked uncommitted changes (`git diff HEAD` non-empty): stop and ask whether to commit them first so the review matches what the PR shows. Untracked files do not block.
3. Find any open PR for this branch; if found, its base becomes `<base>` and call `subscribe_pr_activity` where available. If none exists, wait until Step 6 to open it (unless Step 4b needs a draft sooner).
4. Fetch `<base>` explicitly so single-branch clones get it: `git fetch origin +refs/heads/<base>:refs/remotes/origin/<base>`. If `git merge-base origin/<base> HEAD` fails on a shallow clone, unshallow in one fetch (`git fetch --unshallow origin +refs/heads/<base>:refs/remotes/origin/<base>`, plus the branch refspec if on origin); if histories are still unrelated, stop and tell the driver. Repeat this fetch before every round.
5. **Behind `<base>`:** leave it alone and note it in the close-out (an unasked merge commit is noise). Update by merging `<base>` only when the driver asks or GitHub requires it. Never rebase, force-push, or resolve conflicts without the driver's yes; if merging conflicts, stop and tell them what conflicts. Follow repo docs for generated files, lockfiles, or migrations.
6. **Unpushed commits:** run the repo's checks for what changed, fix any failures, and push (`git push -u origin <branch>`) so the review sees the code the PR will contain.
7. Record baseline diff size: `git diff --shortstat origin/<base>...HEAD`.
8. **UI changes (`verify` in parallel):** if the branch changes user-visible UI and this version has not been verified in a browser, launch the `verify` skill now in a background agent in this checkout and proceed straight to Step 2. Instruct it to report only: no edits, commits, pushes, stashing, branch switches, or sending files to the user (return screenshot paths instead). Any needed "before" capture comes from a `git worktree` of `origin/<base>` on another port, or is reported missing. Wait for its report before Step 3 so its findings sort alongside the code review.

## 2. Review in rounds

Always use the built-in `/code-review` skill — do not add custom review heuristics or second-guess its method, so this skill inherits improvements to `/code-review` automatically. Always pass `--max-findings all`, because Claude is doing the fixing and a cap only hides work.

- **Round 1:** fetch `<base>` (Step 1.4), then invoke `code-review` with `<effort> --max-findings all origin/<base>...HEAD`.
- **Later rounds:** fixes are new code too. Record `<pre-fix sha>` in the brief before fixing, then after pushing review `<pre-fix sha>..HEAD` (or `origin/<base>...HEAD` if `<base>` was merged in or rebased) and verify each prior fix actually resolves its finding. Continue decision numbering from earlier rounds.
- **Stop** after a round with nothing to fix, or after **3 rounds** (or **5** when findings touch auth, security, data loss, money, or concurrency). If the limit is reached with fixes still coming in, stop and raise it as a driver decision — the approach likely needs a rethink. An answer arriving later that changes code gets one review round even past the limit.
- If `/code-review` runs in the background, wait for its result without polling.

## 3. Sort every finding

Read the referenced code before sorting — a finding is a claim to check, not an order. Merge duplicates. **Judge by what happens when the path is hit, not by how often it is likely to be hit.** Put each finding in one bucket:

- **Fix:** a realistic path from a real caller, input, or user action leads to a failure, and the fix is proportionate. Any rare path is still a Fix if hitting it causes a wrong figure (especially money), lost or corrupted data, a silently wrong answer, a security hole, or a stuck user. Prefer fixes that delete or narrow code over ones that add code.
- **Decide:** the right answer depends on something a person knows or owns — product calls (noticeable behaviour/UI beyond the ask, pricing/billing/business rules) or technical calls (security trade-offs, writes to external services, disputing documented repo decisions, major scope expansion, two defensible fixes with different costs, uncertain failure paths).
- **Drop:** far-fetched path, wrong on reading the code, already handled, or a rare cheap failure (error + retry, cosmetic glitch, log line) where the fix costs more than it buys. Record a one-line reason so the driver can overrule. Put worthwhile future ideas under **Follow-ups**.

**Tie-breaker between Fix and Decide (in order):**
1. Money, billing, or security: **Decide**, even when the fix looks obvious.
2. Otherwise, restoring what the PR plainly meant to do: **Fix**, even if user-visible.
3. Otherwise: **Decide**.

**Keep PR size proportional.** After the last round, compare `git diff --shortstat` against Step 1.7. If review rounds grew the PR noticeably, trim bloat (impossible-state guards, unasked options, single-caller abstractions, duplicate checks) while keeping fixes for costly paths. Keep genuinely useful extras (such as helpful shortcuts) and list them under **Also added** in the PR description.

## 4. Post decisions early — before fixing

If there are driver decisions, post them in chat **as soon as sorting finishes and before making the first fix**, so the driver can answer while you work. Also send a `PushNotification` (`"N decisions waiting on <branch or PR>"`; load via `ToolSearch` if deferred, and carry on if unavailable or unsent). Then start Step 5 in the same turn without waiting.

- If there are no decisions: if no PR is open yet, note the target `<base>` in one line so the driver can catch a wrong base before the PR opens (`"No decisions; this will open into <base>."`), then carry on to Step 5. If a PR is already open (so its base is fixed), go straight to Step 5 quietly.
- Use this shape for each decision (keep each to ~8 lines; lead with the concrete consequence in user terms so it stands without opening the code; add a code excerpt only if the choice turns on exact code, max 6 lines; letter 2–4 options with the recommended one first, including "Leave as is" when it is a real choice):

```markdown
Into `<base>`. Fixing <F> clear findings meanwhile (from `<pre-fix sha>`).

**D1 · <decision as a short question>** (`<path>:<line>`)
<What goes wrong or changes for users, in 1–2 sentences.>
- **a** (recommended) <option> — <cost or consequence>
- **b** <option> — <cost or consequence>
- **c** Leave as is — <what that means>

Reply like `D1 a, D2: <your words>`, or `ok` to take every recommendation. Anything you don't mention stays open.
```
- **Step 4b (other owners):** if any decision or area belongs to a named person other than the driver, follow [references/owner-questions.md](references/owner-questions.md).

## 5. Fix and pick up answers

Work through the **Fix** bucket quietly (no commentary between fixes — it pushes the brief up the screen and disrupts text-to-speech). Replies from the driver arrive between tool calls; fold answered decisions straight into the work without waiting for fixes to finish or holding fixes for answers. Never guess an unanswered decision.

- Group commits by problem with messages stating what was wrong.
- Include a test for every logic bug fix where the repo has a test suite (otherwise run it and note how).
- Before pushing, run the repo's fast checks for touched areas and re-read your diff for anything CI would reject.
- Push once per round when its Fix bucket (plus any answers received so far) is done, then run the next review round (Step 2).
- If the driver answers with a standing rule for a *class* of finding, offer in one line to save it to `.claude/pr-review-rules.md` (rule + why).

## 6. Open or update the PR

Read [references/opening-pr.md](references/opening-pr.md) and follow it to create or ready the PR, upload any `verify` screenshots, subscribe to PR activity, and write the problem-first PR description. Once open and subscribed, `steward` handles later PR wake-ups (CI, comments, owner answers, conflicts, and closing).

## 7. Close out

Write the close-out in plain, clear prose matching the user's writing style — not a dense bookkeeping block of round counts and diff stats (mention rounds or size only if hitting the round limit or PR growth matters). Lead with the readiness verdict:

- **Waiting on someone else:** say PR `#<n>` waits for `<name>`'s answers on the PR and not to merge yet.
- **Ready (CI green or no CI, nothing open):** say PR `#<n>` is ready to merge (into `<base>`).
- **CI running and subscribed:** say CI is running on PR `#<n>` and you'll report when it finishes.
- **CI running, not subscribed:** say CI hasn't finished and nothing will wake this session, so check GitHub before merging.
- **Short of ready:** say plainly what is still open or failing.

Briefly summarise what was fixed, any dropped findings (with their one-line reasons and `path:line` where needed to overrule), and any follow-ups or behind-base notes. If `verify` captured UI screenshots, send the few that show the change best with the close-out (`SendUserFile` where available, else their paths).

**Open decisions always come last, in full** — copy each open `D1`/`D2` block with its full context, options, and recommendation right above the prompt box, because the early brief has scrolled out of sight. Never shorten an open decision to a one-line reminder.

On later wake-ups (CI results, owner replies), stay quiet if no action is needed and never repeat open decisions. When the driver or another owner answers, resume from Step 5 (apply, check, push, review the change, update/ready the PR, and close out again).
