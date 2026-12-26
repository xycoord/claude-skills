# Opening or updating the PR

## Creating and readying the PR

- **No PR yet:** open one into `<base>`, ready for review (not a draft), unless a driver decision or a whole-PR question in [owner-questions.md](owner-questions.md) holds the merge. Use the GitHub MCP tools; if unavailable, use the REST API (`gh api repos/<owner>/<repo>/pulls -f base=<base> -f head=<branch> -f title=... -F body=@<file>`, adding `-F draft=true` for a draft). Avoid `gh pr create` in cloud sessions because its GraphQL call is refused by the proxy.
- **Draft PR:** mark it ready once no driver decision or owner question holds the merge (MCP `update_pull_request` with `draft: false`; else in a cloud session `gh api -X POST repos/<owner>/<repo>/pulls/<n>/ccr/ready_for_review`; on a laptop `gh pr ready <n>`). Keep it a draft while one does so nobody merges early.
- **Whole-PR owner questions:** send them now, after the description and screenshots are in place ([owner-questions.md](owner-questions.md)).
- **Subscriptions:** subscribe this session to PR activity (`subscribe_pr_activity`) where available so CI results and replies wake it. Never schedule a check-in to poll CI or replies (`steward` explains why).

## Screenshots

When the PR changes what users see, include the few `verify` screenshots that carry the change (before and after for existing UI) in a small table under the description bullets.

- Use the repo's own screenshot script if it has one.
- Otherwise run `PR_SHOTS_PROTECTED=<base> bash <this skill>/scripts/pr-shots.sh push <files>` to push them to an unmerged side branch (`shots/<branch>`) and print the markdown image lines. Re-run and replace the lines if later fixes change the UI. (`steward` deletes the side branch when the PR closes.)
- Use sample data only, never real people's details: anyone with repo read access can view these images.

## PR title and description

Write a plain-English title saying what changes. Start the description with the **problem as users saw it**, not an implementation inventory:

- Bad: *"Refactor ChecklistRow; add useScrollRestore; update tests."*
- Good: *"Ticking a checklist row on a phone jumped the page back to the top, so people lost their place on long lists. Ticks now keep the scroll position."*

Use this structure (or fit it under the repo's PR template headings if one exists):

```markdown
<What was wrong or missing, and for whom: 1 to 3 sentences. The problem, not the patch.>

- <What changes for users first; mechanism only where a reviewer needs it.>

**Also added:** <each useful extra beyond the ask, in a line> (omit if none)
**How it was checked:** <tests added or run, plus screenshots>
**Not covered:** <anything unreachable after trying> (omit if none)
**Left as they are:** <each dropped finding with its reason> (omit if none)
```

- **Not covered** is strictly for checks this session could not reach after trying, never for things it skipped. Run any check you can reach (CI results, health endpoints) instead of leaving tick-boxes for a person.
- Keep the description current with the latest head.
- End with any session-required attribution lines, and never name a model anywhere in the PR.
