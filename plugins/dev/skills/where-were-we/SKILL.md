---
name: where-were-we
description: Get the user back into this session after time away, with what it is for, where it stands now and what needs them. Use only when they ask ("where were we?", "remind me what this is", "where had we got to?"), never because time has passed. For what other people have done, use the repo's own catch-up skill if it has one.
---

# /where-were-we

The user has been away and has lost the thread. Give them back what they need to carry on, checked against how things are now, not how the conversation left them.

## 1. Check what is true now

Look, and change nothing: no pushes, rebases, comments, closing or cleaning up. If the session had work in hand, it waits until they reply.

- **What was asked for,** and what has been agreed or changed since. If the conversation has been summarised, go back to the transcript for anything you are unsure of.
- **Each PR or issue this session opened or drives:** open, merged or closed; new comments and reviews; failing checks; conflicts with its base.
- **Work that isn't on a PR:** uncommitted or unpushed changes, and anything still running, especially if it costs money.
- **Whether it is still needed:** has the default branch, or another PR, already fixed or replaced it?
- **What is waiting:** questions they haven't answered, and the session's to-do list.

## 2. Tell them

Write for someone who remembers nothing of the conversation. Explain any name or label the session made up, or leave it out. Aim for a minute's reading, giving each PR a line, in this order:

1. **What this is:** the problem and who has it, in a sentence or two.
2. **Where it stands:** what is done, what isn't, and anything that changed since their last message. Give the result, not the history. Link the PRs. Mention checks only if one is failing and you can't fix it.
3. **What needs them,** the most important first: PRs to read or merge, things they said they would do, and each open question in full, with its context, options and your recommendation. If there are more than three questions, ask the ones that hold up the work and name the rest in a line.
4. **Next step:** which of those to do first, or what you will do once they say so.

If the work no longer looks needed, say that first, with the evidence, and ask whether to close it. Closing is always their call.

If nothing needs them, say so and stop.
