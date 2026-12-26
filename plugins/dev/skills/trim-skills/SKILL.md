---
name: trim-skills
description: Cut the bloat from instructions written for Claude (skills, their references, CLAUDE.md files) without losing the rules that prevent real mistakes. Use when asked to trim, shorten or debloat them, and before the review when a branch adds much to them.
argument-hint: "[files or folders] (default: what this branch changed)"
---

# /trim-skills

Instructions grow because each mistake adds a rule, a reason, an example and an exception, and nothing takes one away. This takes away what no longer earns its place. The measure is that Claude behaves the same or better, not the word count.

**Scope:** what was named, or else the instruction files this branch changed: the text it added and whatever that text now repeats. Note the word count first.

## 1. Run Anthropic's audit

Invoke the built-in `claude-api` skill with `prompt-audit <paths>`. It is what `/doctor prompt-audit` runs, and it is updated as models change, so don't copy its checks here. It finds instructions written for older models, stale facts and contradictions, but by design it doesn't shorten. Apply its high- and medium-confidence findings that hold up, and take what it flags to step 4. If it isn't available, carry on and say so.

## 2. Cut

For each instruction, in this order:

1. **Would Claude do it anyway?** Cut it.
2. **Is it said elsewhere?** Keep it where it is read at the moment it matters, and point there.
3. **Does a hook, test or script enforce it?** Cut it, unless knowing in advance saves a failed attempt.
4. **Has the exception ever come up?** If git history and the PRs show no sign of it, cut it.
5. **Is there a story behind it** (a date, a PR, a quote, how it used to work)? Keep the rule, and a few words of reason only where they help apply it to a new case.
6. **Can what is left be said in half the words?** Rewrite it in full sentences, never shorthand.

Never cut for length alone: facts only the people involved know, who decides what, anything protecting money, personal data, security or production, exact commands, and the triggers in a `description`.

## 3. Prove nothing was lost

- Compare old and new rule by rule, and list every rule that is gone. Rewording doesn't count.
- Check that every section, step number and file other text points to still exists.
- Pick three to five real situations that the changed text decides, including each rule you were least sure about cutting. Give one fresh agent the old text and another the new, with the same situations and no hint of what changed, and ask each what it would do. Where they differ for the worse, put the rule back in its shortest form.

## 4. Report

Say how much shorter it is, which rules are gone and why, what the comparison showed, and anything only a person can settle. If the change is going on a PR, put the list of removed rules in the PR description.
