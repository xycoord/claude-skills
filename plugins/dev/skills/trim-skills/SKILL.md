---
name: trim-skills
description: Keep instructions written for Claude (skills, their references, rules, CLAUDE.md files) short and easy to read, without losing the rules that prevent real mistakes. Use before writing or changing any of them, however small the change, again before the review, and when asked to trim, shorten or debloat them.
argument-hint: "[files or folders] (default: the sections this branch changes)"
---

# /trim-skills

Instructions grow because each mistake adds a rule, a reason, an example and an exception, and nothing takes one away. Longer files are followed less reliably, and a person reads every line before merging. The measure is that Claude behaves the same or better, in fewer words.

There are two jobs:

- **Keep it clean, on every change,** whatever the file's length. While writing, change a line before adding one, say each thing once, and correct or delete lines that disagree instead of adding exceptions. Unless the change covers something new, leave the file no longer than it was. Then do every step but 3.
- **Cut hard or reorganise, when a file is over a limit.** Tidying lines won't be enough, so do step 3 as well.

**Scope:** what was named, or else every section this branch changed, old text included, and whatever it now repeats elsewhere. Note each file's length first, whole file included, against the limits in step 3.

## 1. Run Anthropic's audit

Skip this when only a few lines changed. Invoke the built-in `claude-api` skill with `prompt-audit <paths>`. It finds instructions written for older models, stale facts and contradictions, but doesn't shorten. Apply its high- and medium-confidence findings that hold up, and take what it flags to step 5. If it isn't available, carry on and say so.

## 2. Cut

For each instruction, in this order:

1. **Would Claude do it anyway?** Cut it.
2. **Is it said elsewhere?** Keep it where it is read at the moment it matters, and point there.
3. **Does a hook, test or script enforce it?** Cut it, unless knowing in advance saves a failed attempt.
4. **Has the exception ever come up?** If git history and the PRs show no sign of it, cut it.
5. **Is there a story behind it** (a date, a PR, a quote, how it used to work)? Keep the rule, and a few words of reason only where they help apply it to a new case.
6. **Can what is left be said in half the words?** Rewrite it in full sentences, never shorthand.

Keep, or move in step 3 rather than cut: facts only the people involved know, who decides what, anything protecting money, personal data, security or production, exact commands, and the triggers in a `description`.

## 3. When a file is over a limit

| File | Limit | Why |
|---|---|---|
| `SKILL.md` | 5,000 tokens (roughly 3,500 words) and 500 lines | When a long session is summarised, only the first 5,000 tokens of a skill are kept |
| `CLAUDE.md` | about 200 lines, and no very long ones | It loads in every session, and longer files are followed less well |
| `description` | 1,024 characters | A longer one is invalid |

These come from Anthropic's docs for [skills](https://code.claude.com/docs/en/skills) and [`CLAUDE.md`](https://code.claude.com/docs/en/memory). They are ceilings, not targets. If a file is over one, or too long to follow for the job it does, work on the whole file:

1. **Move what only some runs need** into a reference file, linked from `SKILL.md` with when to read it. From a `CLAUDE.md`, move it to one in the subfolder it is about, a path-scoped rule, a skill or a doc. An `@` import doesn't help, because it loads every time too.
2. **Split a skill that does two jobs.**
3. **Put what must never be missed near the top** of what is left.
4. **If it is still too long, cut the rules that matter least,** even good ones, and name each in the report. Ask before cutting anything on the keep list above.

If that would swamp the change you came to make, do it in its own PR straight after. Don't leave it as a note.

## 4. Prove nothing was lost

- Compare old and new rule by rule, and list every rule that is gone or moved. Rewording doesn't count.
- Check that every section, step number and file other text points to still exists.
- If a rule was cut or its meaning changed, pick three to five real situations that the changed text decides, including each rule you were least sure about cutting. Give one fresh agent the old text and another the new, with the same situations and no hint of what changed, and ask each what it would do. Where they differ for the worse, put the rule back in its shortest form.

## 5. Report

Say how many words were added and removed, whether the files are within the limits, which rules are gone and why, what the comparison showed, and anything only a person can settle. If the change is going on a PR, put the word counts and the list of removed rules in the PR description.
