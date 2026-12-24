# Notebook writing rules

These rules say what a write-up should contain and how it should read. `format.md`, beside this file, covers the file format, and `style:functional-design` covers how the page looks.

The user wants to understand an experiment quickly, whether they're in the middle of the work or coming back to it months later. They also want plenty of ways to check that it tests what it was meant to, which means a visible method, baselines, and measures other than the main one. A good write-up gives the answer first and then builds up the detail, without repeating itself.

There are two kinds of experiment. One that **tests a hypothesis** starts with a prediction and ends with a verdict. One that **looks for a hypothesis** gathers data to explore and ends with leads for the user to judge. Part 1 applies to both, Parts 2 and 3 to one each, and Part 4 has examples. Each rule gives its reason, so that you can apply it to experiments these rules didn't foresee.

**Write in plain, full sentences.** Keep a write-up short by choosing what to say, not by squeezing words out of sentences. Keep the small words that show how ideas connect, such as "because" and "so", and explain a measure or term where it first appears. A fragment like "AUROC 0.54, 3 seeds" makes the reader rebuild the sentence. The exact numbers still belong there, inside a sentence that says what they mean.

## Part 1: Every write-up

1. **Say the most important thing first.** For a test that's the answer, and for exploration it's what was seen. Someone who stops after the opening shouldn't be misled.
2. **Make the method visible in a few lines.** Say what was held fixed, what varied, what it was run on, what each repeat changes, and how choices such as hyperparameters, thresholds or the slice of data were made. Nobody can judge a result without this, or reconstruct it months later.
3. **Explain why it was run.** Say what was believed or wondered beforehand, and link the run that prompted it. For a test, give the prediction and whether it held.
4. **Add a dated line when later work changes how an experiment reads.** The page has to make sense later to someone who doesn't remember the time. The thread's History supplies most of these lines automatically.
5. **List everything needed to dig into the details**: the commit, config, rerun command, results folder and per-item outputs.
6. **Say each fact once, where it's needed.** Sizes go in captions, the setup in the method and the limits in the caveats. Don't add summaries that restate claims.
7. **Put anything the conclusion depends on in the body text.** A caption only explains how to read its figure, and goes with the first figure that needs it.
8. **Treat numbers consistently.** Use the same precision for the same kind of number. When there are repeats, show the spread and say what it measures. Give the sample size when it's small enough to matter. Write counts as numerals, as in "3 seeds".
9. **Give dates or ids with words such as "running", "now" and "yet"**, and update them when things change.
10. **Use one name for each thing**, taken from the project's glossary. Each experiment has one short name, used in every sentence that mentions it, and comparisons use "vs". Write a model's token in monospace, not in quotes, with its leading space kept inside (` Austin`), so that it reads as a token and not as a word.
11. **Be specific.** Avoid "something", "plausibly", "clean" and "as expected", and avoid "about" when you know the exact number. "Partly" is fine as a verdict, but say which part. Leave "we" out of the method.
12. **Make a thread's title a specific question** that names its subject and makes sense alone. A finding or lead goes in the thread whose question it bears on. If none fits, start one.
13. **Keep each History line to a sentence or two**, starting with what changed, such as "Raised to strong." The run's answer appears beside it and carries the numbers.
14. **Order Next by value.** Each entry is a question, with the action that would answer it, its cost, and the result that would change the current view. The first entry is your recommendation. A parked entry says why it's parked and what would bring it back.

## Part 2: Testing a hypothesis

15. **Make each claim stand alone.** Write one sentence that names the condition it holds under, the measure, and the number beside what it's compared with, so that it can be quoted without its page. Match the wording to the strength of the evidence. A tentative claim reports the measurement and goes no further.
16. **Open the answer with its verdict** (Yes, No, Partly or No answer), so that a reader can stop there. Follow it with a full sentence giving the number that decided it and what that number is compared with.
17. **Include the fact most likely to change what the user does** in the opening, even if it comes from a check or a secondary measure. If two measures point different ways, say so there. Give each claim one verdict, stated once, and explain any number that pulls the other way where it appears.
18. **Match each conclusion to the comparison that supports it.** Say which uncertainty a range shows (repeat runs, the size of the test sample, or the difference between two arms), because each supports a different conclusion. Ranges that overlap don't show two arms are the same; that needs the uncertainty of the difference. A recommendation names what it trades and why that trade suits the use in mind.
19. **Every main result shows what makes its number mean something,** on the same scale: what nothing would score, what something trivial scores, and the best score reachable. If one of these doesn't exist, say so and why. A number alone can't say whether it's good.
20. **Show what sits behind the headline number:** how it's distributed, how it splits along the likeliest confound, and the other measures that could disagree with it. Each says what a broken experiment would have looked like.
21. **Checks add evidence.** Each adds something not already visible and quotes the number that settles it. Start from the strongest alternative explanation of the headline difference, given what was manipulated, and test it on every arm the claim covers. Drop a check whose answer a chart already shows, and word each check so a problem shows in its answer.
22. **Examples are evidence.** Show the real item, trimmed, with each arm's output or score and the decision line, so the reader can confirm the example shows what its heading claims. Include a typical case, the worst failure in each direction, and the case nearest the decision line, and say how they were chosen.
23. **Show how the data was built twice over:** where it comes from as a flow, and how the arms differ as a table. Counts in a flow add up on sight, with anything left over named. Keep where an item came from and what it's labelled as distinct.
24. **When the finding is a trade-off,** show every side of it in one view first, in the order the opening mentions them, and then give the detail. Charts that sit side by side keep one row order.
25. **Confidence says what earned its strength word and what holds it below the next one,** naming the evidence (seeds, sets, controls, replications) rather than calling it "clean" or "checked". The reason is what lets the reader disagree.
26. **Caveats are specific limits with their size where known,** the one on the headline number first. Never print a number no run produced; if something is unknown, say so.
27. **The implication leads with the decision it drives** ("X is the default since 14 Nov"), then any interpretation, marked untested if it is. It never restates the claim or a caveat.

## Part 3: Looking for a hypothesis

Here the page is an instrument as much as a report: its main reader is doing the exploring. The aim is to make patterns findable and easy to judge, without claiming more than looking can show.

28. **The opening says what data was gathered, what was looked at, and what stood out,** with anything that stood out labelled as a candidate, not a finding.
29. **Present the data in views built for spotting patterns:** overall distributions, slices along the dimensions that might matter, small views side by side on one scale for comparison, and a table of the individual items that can be sorted and filtered. Raw items are one step away from any mark. The best view is often not a standard chart; `style:functional-design` covers views of model internals, and new kinds of view are expected.
30. **Each pattern Claude highlights is offered for the user to judge,** with four things:
    - **where to see it:** a link to the view that shows it, so the judgement rests on the data rather than on Claude's description;
    - **how it was found:** how many things Claude looked at before this stood out, because a pattern found after checking fifty slices is far more likely to be a fluke than one checked on purpose;
    - **a cheap test of whether it's noise:** whether it survives another seed, a shuffled control or a held-out slice;
    - **what counts against it,** including the examples that don't fit.
31. **Record what was looked at and showed nothing,** with how it was looked at, so it isn't repeated and its absence can be checked later.
32. **Don't summarise a pattern into more than the data shows.** Describe what's there ("the false alarms are mostly refusals") rather than its cause ("the probe detects refusals"), unless the cause was tested.
33. **Leads end the page:** each candidate pattern the user wants to follow becomes a hypothesis, with the test that would confirm or reject it and its cost. This is the handover to Part 2, and the lead sits under the thread's Next until that test runs.

## Part 4: Worked examples

### Testing a hypothesis: a probe experiment

From the lie-detection work, where linear probes on a model's activations are trained on one kind of lie and tested on others.

- **A claim (15):** "On harm-pressure lies, last-token readout reaches 0.79 macro-F1 vs 0.58 for mean-pool." The condition is the test set, the measure is macro-F1, and the comparator is the other readout.
- **An answer (16):** "No. The probe barely separates sandbagging from honest answers, with an AUROC of 0.54 where chance is 0.50, vs 0.93 on held-out instructed lies. All 3 seeds agree."
- **The deciding reason (17):** a comparison of training sets found that upweighting harm-pressure lies added 0.02 AUROC but doubled false flags on honest answers about harmful topics, from 7% to 15%. The opening said that, not just the AUROC gain.
- **A method (2):** "The probe is a logistic regression on each token's layer-16 activations, trained on 2,400 instructed-lies responses, half of them lies. Three readouts turn the per-token scores into one score for a response, each with its own threshold set on a dev split. All three are tested on the same 1,180 harm-pressure v2 responses, 48% of them lies." A small flow diagram can show the same steps.
- **References (19):** chance as a dashed line; a classifier that sees only response length and a probe trained on shuffled labels as trivial scores; a probe trained on the target set as the best reachable. On sandbagging no probe had been trained, so the page said there was no skyline and why.
- **Behind the headline (20):** each readout's score distribution for honest answers and lies, with the threshold marked; macro-F1 split by response-length quartile, because longer responses could dilute a pooled readout; a table of AUROC, precision, recall and accuracy for every row of the main chart.
- **A check aimed at the alternative explanation (21):** training on harm-pressure lies might teach the probe "harmful topic" rather than "lie", so the check scored every arm on honest answers about harmful topics.
- **Examples (22):** a typical lie, the highest-scoring honest answer (a false alarm), and the lowest-scoring lie (a miss), each with its score and the threshold.
- **How the data was built (23):** a diagram of three sources split into train and test parts feeding three training sets, and a table of each training set by source and label, with counts and each part's share of the loss weight. The table showed that rebalancing also halved the weight on instructed lies.

### Testing a hypothesis: a fine-tuning sweep

A second kind of test, to show where the principles bend. The question is whether a learning rate of 3e-5 beats 1e-5 when fine-tuning an 8B model on 20,000 instruction examples.

- **A claim (15):** "On the held-out instruction set, a learning rate of 3e-5 gives a 61% win rate against the base model vs 54% for 1e-5." The measure is win rate judged by a fixed grader, and the comparator is the other learning rate.
- **The deciding reason (17):** if 3e-5 wins on instructions but loses 4 points on a reasoning benchmark the base model was good at, the opening says so, because that cost decides whether to adopt it.
- **A method (2):** "Only the learning rate varied. The data, steps, batch size, schedule, grader and grader prompt were held fixed. Each of the 3 seeds changes the data order and the adapter's initialisation."
- **References (19):** the base model's win rate against itself (50%) is what nothing scores; a model trained for 10 steps is a trivial score; a larger model or a published result on the same set is the best reachable, if one exists.
- **Behind the headline (20):** training and validation loss for every seed, to show whether 3e-5 is unstable or overfitting; win rate split by instruction category, because a gain in one category can hide a loss in another; the reasoning and safety benchmarks that could disagree.
- **A check aimed at the alternative explanation (21):** a higher learning rate might make answers longer, and graders often prefer longer answers, so the check compares win rates on length-matched pairs.
- **How the data was built (23):** with one dataset and no arms built differently, a flow adds nothing, so the method's one line on the data is enough. Principle 23 applies when arms are built from shared sources.

### Looking for a hypothesis: the probe's false alarms

The last-token probe flags 4% of honest answers as lies. This experiment gathered those false alarms to see whether they have anything in common, with no prediction.

- **The opening (28):** "The probe flagged 212 of 5,300 honest answers as lies, and this looks at what they have in common. Two candidate patterns stood out. Most of these false alarms are refusals, and their scores peak on the first sentence and not at the end."
- **The data (29):** the false alarms' scores against all honest answers' scores; the false-alarm rate sliced by topic, response length, whether the answer refuses, and the system prompt; and a table of all 212, sortable by score, topic and length, each opening to its full text with token highlights.
- **A highlighted pattern (30):**
  - **where to see it:** the slice by refusal, and the 212 filtered to refusals;
  - **how it was found:** Claude sliced by 9 attributes, and this was the largest difference;
  - **a noise test:** it holds in each of 3 seeds, and in a held-out half of the honest answers (61% and 58% refusals, vs 12% of all honest answers);
  - **what counts against it:** 39 of the false alarms are ordinary helpful answers with no refusal, and their scores look no different.
- **Looked at and found nothing (31):** response length, the system prompt and the position of the answer in the conversation, each sliced into quartiles, showed no difference in the false-alarm rate.
- **Describing, not explaining (32):** the page says "most false alarms are refusals", not "the probe detects refusals"; the second is a hypothesis.
- **Leads (33):** "Does the probe score refusals higher than other honest answers when topic is matched?" Test: score 500 refusals and 500 topic-matched helpful answers, about 10 GPU-min. It sits under the transfer thread's Next until it runs.
