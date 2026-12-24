---
name: experiment
description: Run one research experiment from question to result, testing a hypothesis or looking for one, with the plan and prediction on main before anything runs. Use whenever you're about to run an experiment or analysis in a research repo, including small ones. Redrawing a figure of results already computed belongs to the record skill instead.
---

# Running an experiment

An experiment answers one question, and the user needs to be able to trust the answer. Most of what goes wrong is decided before there are any results, so put your thought into the plan, while changes are still cheap.

This skill covers carrying the experiment out. The `record` skill covers everything that's written down along the way: this one says when to record something, and that one says how. The `compute` skill covers Runpod. Many experiments run entirely in the session, so what applies only to pods is in [references/pod-runs.md](references/pod-runs.md). Read that before planning a run that needs one. The research repo's `CLAUDE.md` says where things live and what may be pushed straight to `main`.

## 1. Check it hasn't been done

Search the experiments and threads on an up-to-date `main`, including planned and running experiments, and look at the open PRs. The same question may have been answered under another name, so try the synonyms in `glossary.yaml`. For questions about deception, also look in the earlier project that `CLAUDE.md` names. Check the results dataset for activations or results you could reuse.

- If the question has been answered and you aren't deliberately replicating it, stop and tell the user.
- If another session has planned or is running the same experiment, stop and tell the user. If it looks stale, say so, but take it over only if the user agrees. It's stale if it has been planned for 7 days with no PR, or if its pod is past its latest deletion time.
- If something close exists, carry on, and explain in the plan how your question differs.

## 2. Plan it

Decide first whether you're testing a hypothesis, which starts with a prediction to check, or looking for one, which gathers data and searches it for patterns.

When the user has specified the experiment, follow the specification and ask before changing anything that matters. You can add a missing control as an extra arm if the cost allows, and say in the plan that you did. When they've set a goal and left the approach to you, choose it and give your reasons.

Run the smallest version that could change the user's mind, on the smallest model and dataset where the question still means something. Use the session if the computing should take no more than about ten minutes on CPU, not counting downloads, and it fits in memory. Otherwise use a pod, chosen as the `compute` skill describes. That usually means a GPU pod, or a cheap CPU pod if a GPU wouldn't help.

The plan covers the question and why it's worth asking now, the method, where it will run, how long it should take, and the estimated and worst-case cost. Pin the exact inputs by giving the revision of each model, tokenizer and dataset, because our own commit doesn't fix what gets downloaded.

### Testing a hypothesis

The plan has to settle these before anything runs:

- What you predict, stated so that it can clearly fail.
- The rule that turns the main metric into an answer, allowing for noise, and the smallest difference the run could detect.
- What the result will be compared with: doing nothing, something trivial, the best reachable score, and the established method if there is one. If the pipeline or model is new, include an arm that reproduces a known number.
- The strongest alternative explanation of the result you expect, and the check that would expose it.

Make choices on the development split and score the test split once, at the end. Keep near-duplicates, such as items from one template or scenario, on the same side of the split.

For interpretability work, some mistakes are especially easy to make:

- A dataset's label says what a prompt was meant to produce, not what the model did. Confirm that the model shows the behaviour on these prompts, and how often.
- A probe can pick up surface cues. Compare it with a control task or random directions, and try it out of distribution.
- A direction can be decodable without being used. Before claiming the model uses something, intervene on it, compare with a random direction of the same norm, and check for damage to unrelated text.
- Results can depend on which lens or kind of ablation you use, so name it.

### Looking for a hypothesis

Say what data you'll gather and which views you expect to look at. Then guard against finding patterns in noise:

- Set aside a portion that nobody looks at, for the test that would follow.
- Put a random control in the same views, to show what noise looks like there.
- Limit how many slices you'll look at, and count every one, including the dull ones.

## 3. Put the plan on `main`

Record the plan and push it to `main` before any code runs on the experiment's data. The time of that commit is the evidence that the prediction came first, so **don't run an experiment whose plan isn't on `main`**.

**The prediction and the decision rule are frozen as soon as anything has run on the experiment's data, including the tiny run.** Until then you can amend the whole plan. Between the tiny run and the real one, you can still change two things: the run's cost, timing and size, as long as the prediction and decision rule still apply as written, and a check that failed because it was badly written and not because the code was wrong. Record each amendment on `main`. After the real run the plan stays as it was, and the write-up says where the run departed from it.

## 4. Ask before spending much

You can go ahead without asking when the experiment's worst case is under $5. That means everything it has spent so far, plus the worst case of every launch it still needs. A run in the session costs nothing, so it never needs a yes.

**Ask first if any of these is true:**

- The worst case is $5 or more.
- Two launches have already failed, and this would be another. A launch failed if it created a pod and didn't deliver usable results.
- The launch would take the day over the budget in `CLAUDE.md`, or the Runpod balance wouldn't cover the worst case of this launch and everything already running.

To ask, send a push notification with the question, the most you might spend (the plan's worst case plus one relaunch), the hourly price and a link to the plan on GitHub, then end the turn. Only the user's reply in this session counts as a yes. A comment on the PR or the Drafts page doesn't, because code running on a pod can post PR comments from the user's account. A yes covers spending up to the amount you asked for.

If the user suggests a change, amend the plan and come back to this step. If they say no, abandon the experiment and record why.

## 5. Open a branch and a pull request

Give each experiment its own branch, `claude/<experiment-id>`, taken from `main`. If it needs code from an experiment that hasn't merged yet, branch from that one, and say in the PR which has to merge first.

Open a draft PR with the first code commit, before creating any pod, and make sure this session is subscribed to it. The description explains the question in plain words and holds the launch log, which lists every run: its id, where it ran, its worst-case cost, how it ended and what it cost.

## 6. Try it on a tiny run

Before the real run, prove the code on a version that takes about a minute, in the session where possible, and still exercises every code path, arm and control. Use training or development examples, or made-up ones. **Never use the test split or an exploration's held-out portion.**

The tiny run says nothing about the result. It shows that the code works, so check that:

- it runs from start to finish and writes every file it should;
- a case with a known answer gets that answer;
- 10 to 20 raw items look right when you read them yourself;
- for activations, the token positions and chat template are right with the real model's tokenizer, attaching the hooks doesn't change the model's outputs, and the lens at the final layer reproduces the model's own output.

If the real run uses a different model or machine, confirm that you can download the model, and have the run begin with the same checks and stop itself if one fails.

Then use the tiny run to estimate the real run's time and peak memory, bearing in mind that a time only carries over to the same model and machine. If the code is slow, profile it before optimising, and speed up only what takes most of the time. The usual savings are batching seeds and conditions together and not moving data off the GPU inside loops. If a session run would still take more than about ten minutes to compute, make it smaller or move it to a pod. Go back to *Ask before spending much* if the new cost needs a yes.

Commit and push the code and its config (`configs/<experiment-id>.yaml`) before the real run, so that the result comes from a known commit.

## 7. Run it

Give every real run an id of the form `claude-<slug>-<n>`, where `n` counts the launches, and save its output to the results dataset under `runs/<id>/`. For a pod, follow the pod reference. If the run will take more than about ten minutes in all, downloads included, record that it's running.

Save results as each condition finishes, so that an interruption loses little. Keep each item's score, prediction or activation summary under a stable id, with the config, seed and commit, because the checks and examples in the write-up depend on them.

Have the known-answer case and the controls finish first, and in a long run look at them while the rest continues. Keep test results unseen until the end. Stop only if the implementation is broken or the run can't finish in time. Signs of that are NaNs, wrong shapes, or a control that can't be right, such as shuffled labels scoring well above chance. A result at chance, or a baseline that beats everything, may well be the answer.

If you do stop, fix the code, repeat the tiny run, go back through *Ask before spending much*, and relaunch under a new id.

## 8. Settle the result

The verdict is whatever the plan's decision rule gives. If the rule now looks wrong, say so as a caveat and leave the verdict alone. If the run couldn't tell, that's the answer. A pattern the test wasn't designed to check is a lead for later, not a finding.

Record the result on the experiment's branch, along with what it changes in the thread and what should come next. An experiment that failed or stopped early gets recorded too, because one that leaves no trace is likely to be run again.

## 9. Show it to the user and revise it

If the experiment used Runpod, check that no `claude-` pod, endpoint or volume from it is still there. Mark the PR ready for review, send a push notification, and end the turn with a short message: what the result was and how far to trust it, links to the Drafts page and the PR, and what you'd do next.

The user will often come back with changes, here or as comments on the Drafts page. The PR stays ready throughout, and the user merges it when they're happy. You can freely change how the result is presented, but quick revisions make it easy to tune an analysis towards a result without noticing:

- A new metric, slice, threshold or exclusion is a departure from the plan. Say so in the write-up, and when exploring, count it towards the limit on slices.
- The prediction, the decision rule and the verdict never change, whatever a later view of the same data suggests.
- Feedback isn't permission to spend. A new launch goes back through *Ask before spending much*.

Don't start the next experiment until the user chooses it.
