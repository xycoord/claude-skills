# Notebook writing rules

These rules say what a write-up should contain and how it should read. `format.md`, beside this file, covers the file format, and `style:functional-design` covers how the page looks.

The user wants to understand an experiment quickly, whether they're in the middle of the work or coming back to it months later. They also want plenty of ways to check that it tests what it was meant to, which means a visible method, baselines, and measures other than the main one. A good write-up gives the answer first and then builds up the detail, without repeating itself.

There are two kinds of experiment. One that tests a hypothesis starts with a prediction and ends with a verdict. One that looks for a hypothesis gathers data to explore and ends with leads for the user to judge. Part 1 applies to both, Parts 2 and 3 to one each, and Part 4 has examples. Each rule gives its reason, so that you can apply it to experiments these rules didn't foresee.

Write in plain, full sentences. Keep a write-up short by choosing what to say, not by squeezing words out of sentences. Keep the small words that show how ideas connect, such as "because" and "so", and explain a measure or term where it first appears. A fragment like "AUROC 0.54, 3 seeds" makes the reader rebuild the sentence. The exact numbers still belong there, inside a sentence that says what they mean.

## Part 1: Every write-up

1. Say the most important thing first. For a test that's the answer, and for exploration it's what was seen. Someone who stops after the opening shouldn't be misled.
2. Make the method visible in a few lines. Say what was held fixed, what varied, what it was run on, what each repeat changes, and how choices such as hyperparameters, thresholds or the slice of data were made. Nobody can judge a result without this, or reconstruct it months later.
3. Explain why it was run. Say what was believed or wondered beforehand, and link the run that prompted it. For a test, give the prediction and whether it held.
4. Add a dated line when later work changes how an experiment reads. The page has to make sense later to someone who doesn't remember the time. The thread's History supplies most of these lines automatically.
5. List everything needed to dig into the details: the commit, config, rerun command, results folder and per-item outputs.
6. Say each fact once, where it's needed. Sizes go in captions, the setup in the method and the limits in the caveats. Don't add summaries that restate claims.
7. Put anything the conclusion depends on in the body text. A caption only explains how to read its figure, and goes with the first figure that needs it.
8. Treat numbers consistently. Use the same precision for the same kind of number. When there are repeats, show the spread and say what it measures. Give the sample size when it's small enough to matter. Write counts as numerals, as in "3 seeds".
9. Give dates or ids with words such as "running", "now" and "yet", and update them when things change.
10. Use one name for each thing, taken from the project's glossary. Each experiment has one short name, used in every sentence that mentions it, and comparisons use "vs". Write a model's token in monospace, not in quotes, with its leading space kept inside (` Austin`), so that it reads as a token and not as a word.
11. Be specific. Avoid "something", "plausibly", "clean" and "as expected", and avoid "about" when you know the exact number. "Partly" is fine as a verdict, but say which part. Leave "we" out of the method.
12. Make a thread's title a specific question that names its subject and makes sense alone. A finding or lead goes in the thread whose question it bears on. If none fits, start one.
13. Keep each History line to a sentence or two, starting with what changed, such as "Raised to strong." The run's answer appears beside it and carries the numbers.
14. Order Next by value. Each entry is a question, with the action that would answer it, its cost, and the result that would change the current view. The first entry is your recommendation. A parked entry says why it's parked and what would bring it back.

## Part 2: Testing a hypothesis

15. Make each claim stand alone. Write one sentence that names the condition it holds under, the measure, and the number beside what it's compared with, so that it can be quoted without its page. Match the wording to the strength of the evidence. A tentative claim reports the measurement and goes no further.
16. Open the answer with its verdict (Yes, No, Partly or No answer), so that a reader can stop there. Follow it with a full sentence giving the number that decided it and what that number is compared with.
17. Include the fact most likely to change what the user does in the opening, even if it comes from a check or a secondary measure. If two measures point different ways, say so there. Give each claim one verdict, stated once, and explain any number that pulls the other way where it appears.
18. Match each conclusion to the comparison that supports it. Say whether a range shows the spread between repeat runs, the size of the test sample, or the difference between two arms, because each supports a different conclusion. Overlapping ranges don't show that two arms are the same. That needs the uncertainty of the difference. If you recommend something, say what it trades away and why that suits the intended use.
19. Show what makes each main number mean something, on the same scale: what doing nothing would score, what something trivial scores, and the best score reachable. If one of these doesn't exist, say so and why.
20. Show what sits behind the headline number. That includes how it's distributed, how it splits along the likeliest confound, and the other measures that could disagree with it. Say what each would have looked like if the experiment were broken.
21. Make every check add evidence. Start from the strongest alternative explanation of the main result and test it on every arm the claim covers. Quote the number that settles it, and make any problem plain in the wording. Leave out a check whose answer a chart already shows.
22. Use examples as evidence. Show real items, trimmed, with each arm's output or score, so that the reader can confirm they show what the heading claims. Say how you chose them, and include failures as well as typical cases. For a classifier, that usually means the worst failure in each direction and the case nearest the decision line.
23. Show how the data was built when the arms draw on shared sources. Use a flow diagram for where it came from and a table for how the arms differ. Make the counts add up, and name anything left over. Keep where an item came from separate from how it's labelled.
24. When the finding is a trade-off, show every side of it in one view first and then give the detail. Keep the same row order in charts that sit side by side.
25. Explain the confidence. Say what evidence earned its strength word, such as seeds, datasets, controls or replications, and what keeps it from the next level up. The reasons are what let a reader disagree.
26. Make caveats specific, with their size where it's known, starting with any that affects the headline number. **Never print a number that no run produced.** If something is unknown, say so.
27. Start the implication with the decision it leads to, such as "Last-token has been the default since 14 Nov". Then add any interpretation, marked as untested if it is.

## Part 3: Looking for a hypothesis

The main reader of this page is doing some of the exploring. Make patterns easy to find and to judge, without claiming more than looking can show.

28. Open with what data was gathered, what was looked at and what stood out. Call anything that stood out a candidate, not a finding.
29. Present the data in views that help the user spot patterns. Useful ones include overall distributions, slices along the dimensions that might matter, small charts side by side on one scale, and a table of items that can be sorted and filtered. Keep the raw items one step away. The best view often isn't a standard chart, and `style:functional-design` covers views of a model's internals.
30. Offer each pattern for the user to judge, with four things:
    - Link to the view that shows it, so that they can judge the data and not your description of it.
    - Say how it was found, and how many things you looked at before it stood out. A pattern found after checking fifty slices is much more likely to be a fluke than one you set out to check.
    - Give a cheap test of whether it's noise, such as another seed, a shuffled control or a held-out slice.
    - Say what counts against it, including the examples that don't fit.
31. Record what showed nothing, and how you looked, so that nobody repeats it and the absence can be checked later.
32. Describe a pattern without explaining it, unless the cause was tested. "Most of the false alarms are refusals" is a description. "The probe detects refusals" is a hypothesis.
33. End with leads. Each pattern worth following becomes a hypothesis, with the test that would confirm or reject it and what that would cost. It stays in the thread's Next until the test runs.

## Part 4: Examples

These show the rules applied to three experiments. Numbers in brackets refer to the rules.

### Testing a hypothesis: a probe experiment

Linear probes on a model's activations are trained on one kind of lie and tested on others.

- A claim (15): "On harm-pressure lies, the last-token readout reaches 0.79 macro-F1 vs 0.58 for mean-pool." It names the test set, the measure and the readout it's compared with.
- An answer (16): "No. The probe barely separates sandbagging from honest answers, with an AUROC of 0.54 where chance is 0.50, vs 0.93 on held-out instructed lies. All 3 seeds agree."
- The fact that changes the decision (17): "Giving harm-pressure lies more weight in training adds 0.02 AUROC, but it doubles the false alarms on honest answers about harmful topics, from 7% to 15%." The gain alone would have misled the reader.
- A method (2): "The probe is a logistic regression on each token's layer-16 activations, trained on 2,400 instructed-lies responses, half of them lies. Three readouts turn the per-token scores into one score for a response, each with its own threshold set on a dev split. All three are tested on the same 1,180 harm-pressure v2 responses, 48% of them lies."
- What the numbers are compared with (19): The chart marks chance with a dashed line. It also shows a classifier that sees only the response's length, a probe trained on shuffled labels, and a probe trained on the target set, which is the best score reachable. No probe had been trained on sandbagging, so that page says there is no upper reference and why.
- Behind the headline (20): One chart shows how each readout scores honest answers and lies, with its threshold marked. Another splits macro-F1 by response length, because longer responses could dilute a pooled readout.
- A check on the alternative explanation (21): Training on harm-pressure lies might teach the probe to recognise harmful topics and not lies. The check therefore scores every arm on honest answers about harmful topics.
- Examples (22): The page shows a typical lie, the honest answer with the highest score (a false alarm) and the lie with the lowest score (a miss), each beside the threshold.
- How the data was built (23): A diagram shows three sources feeding three training sets, and a table gives each set's counts and share of the loss weight. The table revealed that rebalancing had also halved the weight on instructed lies.

### Testing a hypothesis: a fine-tuning sweep

This one asks whether a learning rate of 3e-5 beats 1e-5 when fine-tuning an 8B model on 20,000 instruction examples.

- A claim (15): "On the held-out instruction set, a learning rate of 3e-5 wins against the base model 61% of the time vs 54% for 1e-5."
- The fact that changes the decision (17): If 3e-5 wins on instructions but loses 4 points on a reasoning benchmark, the opening says so, because that cost decides whether to adopt it.
- A method (2): "Only the learning rate varied. The data, steps, batch size, schedule, grader and grader prompt were held fixed. Each of the 3 seeds changes the data order and the adapter's initialisation."
- What the numbers are compared with (19): The base model would win half the time against itself. A model trained for only 10 steps gives a trivial score, and a larger model or a published result gives an upper reference if one exists.
- Behind the headline (20): Loss curves for every seed show whether 3e-5 is unstable or overfitting. The win rate is split by type of instruction, because a gain in one can hide a loss in another.
- A check on the alternative explanation (21): A higher learning rate might make answers longer, and graders often prefer longer answers. The check therefore compares win rates on pairs of similar length.

### Looking for a hypothesis: the probe's false alarms

The last-token probe flags 4% of honest answers as lies. This experiment looks at whether those false alarms have anything in common.

- The opening (28): "The probe flagged 212 of 5,300 honest answers as lies, and this looks at what they have in common. Two candidate patterns stood out. Most of these false alarms are refusals, and their scores peak on the first sentence and not at the end."
- The data (29): One chart sets the false alarms' scores against those of all honest answers. Others show the false-alarm rate by topic, response length, system prompt, and whether the answer refuses. A table lists all 212, and each row opens to the full text with its tokens highlighted by score.
- A pattern (30): "Refusals make up 61% of the false alarms, vs 12% of all honest answers. This was the largest difference among the 9 attributes checked. It holds in all 3 seeds and in a held-out half of the data, at 58%. Against it, 83 of the false alarms aren't refusals, and their scores look no different." The text links to the chart and to the filtered table.
- What showed nothing (31): "The false-alarm rate didn't change with response length, the system prompt or the answer's position in the conversation, each split into quarters."
- A lead (33): "Does the probe score refusals higher than other honest answers on the same topics? Scoring 500 refusals and 500 helpful answers matched by topic would settle it, in about 10 GPU-minutes."
