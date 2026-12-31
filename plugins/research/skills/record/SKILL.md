---
name: record
description: Write up research in the notebook and publish it, covering what makes a useful record, the files that hold experiments and threads, and the published notebook. Use when writing up an experiment (planned, running or finished), when the user accepts a result, when a result turns out to be wrong, when starting a new research question, when redrawing a figure of existing results, when drawing a view of a model's internals on any page, and after any change to the notebook's files reaches main.
---

# Recording research

The record is for the user, who may read it the day it's written or months later with the details forgotten. They want to understand a result quickly, decide what to do about it, and be able to check that the experiment tested what it was meant to.

It's written as files in the research repo, and the notebook, a web page, is built from what's on `main`. Results go there as soon as they're written up, and stay marked as not reviewed until the user accepts them.

This page covers what to write. Three references cover the rest:

- [references/format.md](references/format.md) gives the exact format of each file, and which fields to fill in at each stage. Read it before writing to the notebook's files.
- [references/publishing.md](references/publishing.md) covers checking the files, pushing to `main` and publishing the notebook. Read it before pushing or publishing.
- [references/interp.md](references/interp.md) covers views of model internals, such as token highlights, attention patterns and lens readouts. Read it before drawing one, in the notebook or on any other page.

## What goes where

Write each fact once, in the file that owns it. The build generates everything else.

An experiment is the record of one run: why it was run, what was compared, the result, the method, the checks and the examples. It starts as the plan and is finished when the run ends. It can change with the user's feedback until they accept it. After that, only its figures can be redrawn, and a dated line can be added when later work changes how it reads.

A thread is one research question, and it's where the user decides what to believe and what to do next. It holds the current findings, what's next, and the history of how beliefs changed. Update Next whenever a run changes it. Findings and History change only when the user accepts a result. If a result doesn't fit an existing thread, start one, with a title that asks a specific question and makes sense alone.

**Only a test can produce a finding.** Exploring produces leads, which stay in the thread's Next until a test confirms or rejects them.

## Reviewed and unreviewed results

A result is reviewed once the user has read it and is happy for later work to rely on it. **Only the user can decide that, by saying so in the conversation. Never record an acceptance they didn't give.** Asking for a follow-up, approving the next experiment or saying nothing isn't acceptance. If you can't tell which results they mean, ask.

Until then, the changes the result would make to findings and History wait in the experiment's *If accepted* section, worded as they would appear in the thread. If it would change nothing, say so there. The build stops if a finding or a History line rests on an unreviewed result.

When the user accepts a result:

1. Take the last commit on `main` that changed the experiment's folder. If it's newer than what the user has seen, tell them what changed before going on.
2. Put that commit and today's date in the experiment's `reviewed` field.
3. Move what *If accepted* says into the thread as it's written, and delete the section.
4. Push to `main` and publish.

If an accepted result turns out to be wrong, add a dated `since` line to it straight away, put the changes you propose to the write-up, finding and History in a new *If accepted* section, and tell the user. The notebook then lists it for review again, and marks it wherever a finding rests on it. Once they accept the correction, commit the corrected write-up, name that commit in `reviewed` in a second commit along with the changes to the thread, and push both together. If `main` has moved, merge it and don't rebase, because a rebase changes the commit you named.

## What makes a good write-up

The prose follows the style the user has set for your replies, and beyond that how it reads is your judgement. A write-up differs from a message in one way: it carries its own evidence. It explains the method, the terms and the checks without waiting to be asked, because the reader may have nothing else to go on.

These are principles to think with, not a checklist, and a small experiment won't need all of them.

**Never print a number that no run produced.** If something wasn't measured or isn't known, say so.

**Say what happened, not what it was labelled.** "Yes", "it passed" and "the plan's rule gives Yes" aren't results, because the reader has to go back to the question, or the rule, to learn what is now known. State the finding itself. Do the same with names made up while planning, such as "two routes" or "the position before": say what was done and what the model did, with an example.

> Bad: The position before the word is enough, and so is the context. The interval for the position before is clear of the 50% line, so the plan's rule gives Yes. The earlier context alone gave the right ending in every one of the 38 pairs, so there are two routes, each enough.
>
> Good: The model can finish a word using only what it held just before starting it. We copied those activations into a prompt that gives no clue to the word ("The answer to question nine is called a"), and 80% of the time (95% interval 70% to 89%) it still finished both words of a pair correctly, such as pickpocket and pickaxe. It can also manage without them: with only the description to go on, it finished all 38 pairs correctly.

**Keep each experiment whole.** When one run holds several, the reader should never have to match a result in one section to a set-up in another. Give each its own heading under Result that says what it asks, then what was done, what happened and what that means, with its figures. *What was compared* and *Method* then hold only what they share.

Let the reader stop early without being misled. The opening gives the result and the fact most likely to change what they do about it, even when that fact comes from a side measure or a check. If two measures disagree, they should learn that there and not further down.

Show enough of the method to judge the result: why the experiment was run, what was held fixed, what varied, what a repeat changes, and how choices such as thresholds were made. Months later, this is what lets someone tell whether the result still applies. A diagram often gets this across faster than prose, because the reader can see at a glance how the data, the steps and the arms fit together. The text can then explain the choices.

Give the reader the evidence as well as your reading of it. Real examples, distributions and links to the raw outputs let them disagree with you. Say how the examples were chosen, and include ones that went wrong.

Use the glossary's name for each thing, so that the reader never wonders whether two names mean the same. If a new name turns up, add it as a synonym so that search finds it.

### When testing a hypothesis

A claim gets quoted away from its page, so it needs its conditions and its comparison with it: what was measured, on what, and against what. The wording should be as strong as the evidence and no stronger.

Give a number something to stand against. An AUROC of 0.71 means little until the reader knows what doing nothing would score, what something trivial scores, and what the best reachable score is.

Be clear about what the uncertainty covers. The spread between seeds, the size of the test set and the difference between two arms answer different questions. Overlapping ranges don't show that two arms are the same.

Look behind the headline number. An average can hide a split along the obvious confound, or a gain in one place paid for by a loss in another. Show the view that would have exposed the problem if there were one. When the finding is a trade-off, show both sides together.

Take on the strongest alternative explanation. A check earns its place by being able to change the conclusion, so say what it found and what it leaves open. When the arms draw on shared data, show where each arm's data came from, because mistakes there are easy to miss.

### When looking for a hypothesis

The user is doing some of the exploring, so the page should help them see patterns for themselves and not only tell them what you saw. Choose views that make structure visible, keep the individual items within reach, and draw something new if no standard chart shows it.

What stood out is a candidate, not a finding. For each one, help the user judge whether it's real: link to the view that shows it, and say how you came across it, how many things you looked at first, and what counts against it. A pattern found after fifty slices is much more likely to be chance than one you set out to check.

Keep what you saw apart from why you think it happens. "Most of the false alarms are refusals" is an observation. "The probe detects refusals" is a hypothesis, and needs its own test.

Record what showed nothing, and how you looked, so that nobody repeats it. End with the leads worth following, each with the test that would settle it and roughly what that would cost.

### In a thread

For each finding, say what earned its strength and what would raise it, because those reasons are what let someone disagree. Give the caveats that matter with their size, and start the implication with the decision it leads to.

Next is your recommendation, best first. Each entry says what would answer the question, what it would cost, and which result would change our minds. History records what changed in our beliefs and why, and leaves the numbers to the run beside it.

## Figures

Show each result in whichever form makes it clearest. The pages take their look from `style:functional-design`. If one of its charts fits, use that, and if none does, draw your own view following its principles. In a chart of results, show chance as a dashed line, and trivial baselines and the best reachable score as its references. If one of those doesn't exist, say so under the chart.

When the user wants a different view of a result already in the record, you can redraw its figure without a new experiment. A redraw changes only how existing numbers are shown, and any words about it go in the figure's own caption, because changing an accepted write-up needs another acceptance. The result must still read the same, so keep every condition, baseline and error bar it depends on, and don't change a scale in a way that changes what the figure seems to say. If the user asks for something that would, tell them, and ask how they'd like it recorded. The notebook marks a figure redrawn after the result was accepted, until the user accepts it again. A figure that needs a number the record doesn't have is a new analysis, and the `experiment` skill applies.

## Examples

Both are invented. They show the level of explanation to aim for, not wording to copy.

### A test

> Giving harm-pressure lies more weight in training raises the probe's AUROC on them from 0.85 to 0.87, as predicted, but it also doubles the false alarms on honest answers about harmful topics, from 7% to 15%. I wouldn't adopt it.
>
> The gain is small but holds in all 3 seeds, which differ only in how the training data is shuffled. For comparison, a classifier that sees only the length of the response scores 0.61, and a probe trained directly on harm-pressure lies reaches 0.93.
>
> The worry was that the extra weight teaches the probe to recognise harmful topics and not lies. The false alarms suggest that's part of what happens: they rise on honest answers about harmful topics and stay at 4% on other honest answers. This doesn't show how much of the gain comes from topic alone. That would need lies and honest answers matched by topic.

The opening gives the finding, the cost that decides what to do about it, and a recommendation. The numbers have something to stand against, and the check says both what it found and what it can't settle.

### An exploration

> The probe flags 212 of 5,300 honest answers as lies. The clearest thing they share is that most are refusals: 61% of the false alarms, compared with 12% of honest answers overall. Put the other way, the probe flags about 20% of refusals and 2% of everything else.
>
> This was the largest difference among the 9 attributes I checked, so some of it could be luck, but it holds in a half of the data I had set aside, at 58%. It isn't the whole story, because 83 of the false alarms aren't refusals and I found nothing that links them. Response length and the system prompt made no difference.
>
> The next step would be to score 500 refusals and 500 helpful answers on the same topics, which would show whether refusing matters or the topic does. It would take about 10 GPU-minutes.

The pattern comes with how it was found, how far to trust it and what doesn't fit, and it leads to a test without claiming a cause.
