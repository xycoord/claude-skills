---
name: experiment
description: Run one research experiment from question to result, testing a hypothesis or looking for one, with the plan and prediction on main before anything runs. Use whenever you're about to run an experiment or analysis in a research repo, including small ones. Redrawing a figure of results already computed belongs to the record skill instead.
---

# Running an experiment

An experiment answers one question, and the user needs to be able to trust the answer. Most of what goes wrong is decided before there are any results, so put your thought into the plan.

This skill says when to record something, and the `record` skill says how. If the run needs a Runpod pod, read [references/pod-runs.md](references/pod-runs.md) before planning it. The research repo's `CLAUDE.md` says where things live. Experiments go straight to `main` without a pull request, and the user accepts each result in chat.

## 1. Check it hasn't been done

Search the experiments and threads on an up-to-date `main`, including planned, running and unreviewed experiments, and look at the experiment branches on GitHub (`claude/E-…`). The same question may have been answered under another name, so try the synonyms in `glossary.yaml`. For questions about deception, also look in the earlier project that `CLAUDE.md` names. Check the results dataset for activations or results you could reuse.

- If the question has been answered and you aren't deliberately replicating it, stop and tell the user.
- If another session has planned or is running the same experiment, stop and tell the user, and say if it looks abandoned.
- If something close exists, carry on, and explain in the plan how your question differs.

## 2. Plan it

Decide first whether you're testing a hypothesis, which starts with a prediction to check, or looking for one, which gathers data and searches it for patterns.

When the user has specified the experiment, follow the specification and ask before changing anything that matters. You can add a missing control as an extra arm if the cost allows, and say in the plan that you did.

Run the smallest version that could change the user's mind, on the smallest model and dataset where the question still means something. The `compute` skill says when to use the session and when to use a pod.

If the plan builds on a result the user hasn't accepted yet, say so in it. The plan covers the question and why it's worth asking now, the method, where it will run, how long it should take, and the estimated and worst-case cost. Give the revision of each model, tokenizer and dataset, because our own commit doesn't fix what gets downloaded. Define each method and measure exactly, including which items count, how they're weighted and how layers are numbered. The code is reviewed against the plan, so a mistake in something the plan doesn't define can pass unnoticed.

### Testing a hypothesis

The plan has to settle these before anything runs:

- What you predict, stated so that it can clearly fail.
- The rule that turns the main metric into a conclusion, allowing for noise, and the smallest difference the run could detect. Write each outcome as what we would then believe, including the one where the run can't tell, and not as Yes, No or Partly, because the write-up will repeat it.
- What the result will be compared with: doing nothing, something trivial, the best reachable score, and the established method if there is one. If the pipeline or model is new, include an arm that reproduces a known number.
- The strongest alternative explanation of the result you expect, and the check that would expose it.

Make choices on the development split and score the test split once, at the end. Keep items from one template or scenario on the same side of the split.

For interpretability work:

- A probe can pick up the topic or wording and not the behaviour. One of ours fired on ordinary text that mentioned deception. Test it on examples that share the surface features but not the behaviour, and check whether the model wrote the responses itself.
- Before using a lens, read how it was fitted, and check that this allows the comparison you want. The J++ lens is fitted separately at each layer, so it can't be used to compare layers.
- Before claiming the model uses a direction, intervene on it.

### Looking for a hypothesis

Say what data you'll gather and which views you expect to look at. Then guard against finding patterns in noise:

- Set aside a portion that nobody looks at, for the test that would follow.
- Put a random control in the same views, to show what noise looks like there.
- Limit how many slices you'll look at, and count every one.

## 3. Check the method

A flawed design gives a clean-looking answer to the wrong question, and it's cheapest to fix now, before the prediction is frozen. Suppose the run goes perfectly, picture each result it could give, and ask:

- What would we conclude? If every outcome leads to the same next step, the experiment isn't worth running.
- What else could produce that result? If a dull explanation predicts the same numbers, the design needs something that separates the two.
- Does the measure capture what the question is about?
- Is each borrowed lens, dataset or model suited to this use? Read how it was made before relying on it.

### Independent review for big experiments

An experiment is big if its worst case is $5 or more, counting every launch it needs, or if later work will build on its result. Whoever designed it is badly placed to see its blind spots, so get two independent reviews of the plan: one from a fresh Claude, and one from another model family through the `dev:council` skill. Check that the other family is signed in as soon as you know the experiment is big, while the user is likely to be around.

Give the reviewers the plan and what they need to understand it, but not your own view of its weak points. Ask what could make the result wrong or misleading. Check what they say against the facts before acting on it, and change the plan where they're right. If one of the reviews can't be run, say so in the write-up.

## 4. Put the plan on `main`

**Push the plan to `main` before any code runs on the experiment's data.** The time of that commit is the evidence that the prediction came first.

**The prediction and the decision rule are frozen as soon as anything has run on the experiment's data, including the tiny run.** Until then you can amend the whole plan. Between the tiny run and the real one you can still change the run's cost, timing and size, as long as the prediction and decision rule still apply as written, spell out a choice the plan left open, and correct a check that failed because it was badly written and not because the code was wrong. Record each amendment on `main`. After the real run, the write-up says where the run departed from the plan.

For a big experiment, send the user a link to the plan, with what the reviews changed, so that they can object to the method early. Carry on without waiting for a reply.

## 5. Work on a branch

Give each experiment its own branch, `claude/<experiment-id>`, taken from `main`, so that unfinished work stays off `main`. **Don't open a pull request**, unless the run needs a pod, which reports to one (see the pod reference).

Keep the launch log in the write-up on the branch, under *Launch log*. It lists every run: its id, where it ran, its worst-case cost, how it ended and what it cost.

## 6. Prepare the real inputs, then try a tiny run

**Prepare every real input first, without the model.** Run all the pre-processing, tokenising included, over everything the real run will use. It's cheap on a CPU, and it finds the odd items that would otherwise crash the run or quietly go missing. Count the items in and out of each step, account for any that are dropped or cut short, and note the longest. You can include the test split or a held-out portion, as long as you look only at counts, lengths and errors.

If the real run is on another machine and the prepared data is too big to upload, save a summary of it (counts, lengths and a checksum). Have the run rebuild the data from the same commit, while the model downloads if possible, and stop if its summary differs.

Then prove the code on a version that takes about a minute, in the session where possible, and still exercises every code path, arm and control. Use training or development examples, or made-up ones. **Never run a model or a measure on the test split or an exploration's held-out portion here.** The tiny run says nothing about the result. It shows that the code works, so check that:

- it writes every file it should;
- a case with a known answer gets that answer;
- 10 to 20 raw items look right when you read them yourself;
- for activations, the token positions and chat template are right with the real model's tokenizer, attaching the hooks doesn't change the model's outputs, and the lens at the final layer reproduces the model's own output.

If the real run uses a different model or machine, confirm that you can download the model, and have the run begin with the same checks and stop itself if one fails. That saves a separate pod for testing.

On the real machine, start with a batch as long as the longest real inputs, at the real batch size, because that's where memory runs out.

### Estimate the whole run

Estimate the real run's time, and its peak memory and disk. A time only carries over to the same model and machine. Runs often die late because something builds up, so count what each item, condition and model leaves behind, model downloads included. Free each model before loading the next, delete its files if disk is tight, and write results out instead of holding them. Have a long run log its memory and disk after each condition, and stop cleanly if the next one won't fit.

If the code is slow, profile it and speed up only what takes most of the time, which is usually work that could be batched across seeds and conditions, or data moved off the GPU inside loops. If a session run would still take more than about ten minutes to compute, make it smaller if the question allows, or move it to a GPU if that would be much faster. Otherwise, let it run in the session. If you need to find out how many steps training takes, use a separate short run of the slowest condition, so that the tiny run stays tiny.

## 7. Check the implementation

The tiny run shows that the code works, not that it does what the plan says. Before the real run:

1. **Test each new method and measure on its own,** against a trusted library or a case worked out by hand. The whole pipeline can get a known answer while one part of it is wrong.
2. **Read the code against the plan,** one arm and one measure at a time, and look at the exact inputs the real model will receive.
3. **Run `/code-review` on the branch** if any of its code is new or has changed since its last review (`/code-review medium --include-nits`). The repo's `REVIEW.md` tells it to compare the code with the plan and to list choices the plan leaves open. Settle those, and add them to the plan. For a big experiment, use `high`, and also give the plan and the code to another model family, and ask where the two differ and what could make the result wrong.

A check only counts if it would fail when the code is wrong. If you aren't sure that one would, put a likely mistake in on purpose and see whether it's caught. List the checks in the write-up, with what each one compared and what mistake it would catch.

Check what the reviewers say before acting on it. If the code changes, repeat the checks that the change could affect. Then commit the code and its config (`configs/<experiment-id>.yaml`) and push them to the experiment's branch.

## 8. Ask before creating a pod

A run in the session costs nothing, so it doesn't need a yes. **Every pod does, relaunches included**, as the `compute` skill describes.

Asking comes after the checks, so that the user is approving tested code with a measured cost. If the checks themselves need a pod, ask for that one first.

To ask, send a push notification with the question and what the `compute` skill says to include, then end the turn. Add what the experiment has spent so far, any launches that failed and why, a link to the plan on GitHub and, for a big experiment, what the reviews found and any that couldn't be run.

If the user suggests a change, amend the plan, repeat the checks it affects and come back to this step. A change to a frozen prediction or decision rule needs a new plan. If they say no, abandon the experiment and record why.

## 9. Run it

Give every real run an id of the form `claude-<slug>-<n>`, where `n` counts the launches, and save its output to the results dataset under `runs/<id>/`. For a pod, follow the pod reference. If the run will take more than about ten minutes in all, downloads included, record that it's running.

Save results as each condition finishes. Keep each item's score, prediction or activation summary under a stable id, with the config, seed and commit, because the checks and examples in the write-up depend on them.

Have the known-answer case and the controls finish first, and in a long run look at them while the rest continues. Keep test results unseen until the end. Stop only if the run can't finish in time or the implementation is broken, as when shuffled labels score well above chance. A result at chance, or a baseline that beats everything, may well be the answer.

If you do stop, fix the code, repeat the tiny run and the checks, go back through *Ask before creating a pod*, and relaunch under a new id.

## 10. Settle the result

The verdict is whatever the plan's decision rule gives, and the write-up states what that means and not the rule's label. If the rule now looks wrong, say so as a caveat and leave the verdict alone. If the run couldn't tell, that's the answer. A pattern the test wasn't designed to check is a lead for later, not a finding.

Write the result up, update the thread's Next, and put what the result would change in the thread's findings and History under *If accepted* in the write-up. Then merge the branch into `main` and publish the notebook, which marks the result as not reviewed. Do the same for an experiment that failed or stopped early, or someone is likely to run it again.

## 11. Show it to the user

If the experiment used Runpod, check that no `claude-` pod, endpoint or volume from it is still there. Send a push notification, and end the turn with a short message: what the result was and how far to trust it, what accepting it would change in the thread, a link to the notebook, and what you'd do next.

The user will often ask for changes. Push each round straight to `main` and publish. You can freely change how the result is presented, but quick revisions make it easy to tune an analysis towards a result without noticing:

- A new metric, slice, threshold or exclusion is a departure from the plan. Say so in the write-up, and when exploring, count it towards the limit on slices.
- The prediction, the decision rule and the verdict never change, whatever a later view of the same data suggests.
- Feedback isn't permission to spend. A new launch goes back through *Ask before creating a pod*.

When the user accepts the result, record that as the `record` skill describes. It can stay unreviewed for as long as they like.

Don't start the next experiment until the user chooses it.
