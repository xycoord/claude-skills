# Step 4b: Questions for another owner

Use this only when the repo's `CLAUDE.md` or `CONTRIBUTING` gives a decision or area to a **named person other than the driver** with a GitHub login. `CODEOWNERS` does not count (GitHub requests those reviews automatically, and it names reviewers rather than decision owners). A team, or a person without a GitHub login in the docs, goes to the driver instead with a note on who else should see it.

## Rules

1. **Check whether you can settle it yourself first.** Anything answerable from the code, repo docs, GitHub, or public documentation is not a question for a person.
2. **Open a draft PR if none exists.** Use the description format from [opening-pr.md](opening-pr.md) as far as it goes, and call `subscribe_pr_activity` straight away so their answer wakes this session. Step 6 marks the PR ready once the answer is applied.
3. **Post one PR comment addressed to them:**
   - Start with `<!-- handover:ask to=<their GitHub login> -->`
   - Mention `@<login>` and give one line on what the PR does.
   - List each question as `Q1`, `Q2`, and so on in the brief's shape (consequence in user terms first, 2–4 options with the recommended option first).
   - End with: `Reply like Q1 a, Q2 b · ok takes every recommendation`.
   - Request their review on the PR as the "your turn" signal.
4. **Tell the driver in the brief** that those questions went to `<name>` on the PR and not to merge until answered.
5. When their reply wakes this session, follow `steward` to apply it.

## Timing

- **A question about a single finding** goes out right after the driver's brief and before the first fix, because it stands regardless of other fixes and may take hours to answer. Do not fix that finding before they answer.
- **A question about the PR as a whole** goes out at Step 6 once the last review round found nothing to fix, so they judge the finished description, screenshots, and code. Keep the PR as a draft until answered. If the branch later changes in a way the question covers, edit the comment to match and say so in one line.
