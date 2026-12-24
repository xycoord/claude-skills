---
name: experiment
description: Run one research experiment from question to result, testing a hypothesis or looking for one, with the plan and prediction on main before anything runs. Use whenever you're about to run an experiment or analysis in a research repo, including small ones. Redrawing a figure of results already computed belongs to the record skill instead.
---

# Running an experiment

An experiment answers one question, and the user needs to be able to trust the answer. Most of what goes wrong is decided before there are any results, so most of this skill is about planning, while changes are still cheap.

The research repo's `CLAUDE.md` says where things live and what may be pushed straight to `main`. The `record` skill covers the file format, the write-up and publishing the notebook. The `compute` skill covers Runpod. Many experiments run entirely in the session and need no pod, so everything that applies only to pods is in [references/pod-runs.md](references/pod-runs.md). Read that before planning a run that needs one.

## 1. Check it hasn't been done

Make a separate copy of `main` for plans, status changes and publishing, so they never mix with the work on the experiment's branch. Create it once with `git worktree add --detach <scratchpad>/main origin/main`. If git says the path is registered but missing, run `git worktree prune` first. Another session may have pushed since you last looked, so run `git fetch` and `git checkout --detach origin/main` in it before each use. Then check that the published notebook isn't behind `main`, as the `record` skill describes.

Search the experiments and threads in that copy for your question. The same question may have been answered under another name, so include the synonyms in `glossary.yaml`. Look at planned and running experiments and at open PRs too. Check the results dataset for activations or results you could reuse instead of making them again. For questions about deception, also look in the earlier project that `CLAUDE.md` names.

What you find decides what to do next:

- If the question has been answered and you aren't deliberately replicating it, stop and tell the user.
- If another session has planned or is running the same experiment, stop and tell the user. If that experiment looks stale, say so, but take it over only if the user agrees. It's stale if it has been planned for 7 days with no PR, or if its pod is past its latest deletion time.
- If something close exists, carry on, and explain in the plan how your question differs.

Finally, find the thread the question belongs to, or start one if none fits. Most experiments come from an item in a thread's Next, and that item becomes this experiment's entry. If yours didn't, add one.

## 2. Decide what kind of experiment it is

If it starts with a prediction to check, it's testing a hypothesis (`mode: test`). If it gathers data to look for patterns, it's looking for one (`mode: explore`). The two are planned and written up differently, so decide this first.

How much freedom you have depends on the request. When the user has specified the experiment, follow the specification and ask before changing anything that matters. If it lacks a reference or control that this skill asks for, add that as an extra arm when the cost allows and say in the plan that you added it, but don't drop or change anything the user named. When the user has set a goal and left the approach to you, choose the approach and give your reasons in the plan.

## 3. Choose the size and where it runs

Run the smallest version that could change the user's mind, using the smallest model and dataset on which the question still means something.

Run it in the session if the computing should take no more than about ten minutes on CPU, not counting downloads, and it fits in the session's memory. That covers small models, fitting probes, plotting, and analysis of results or weights already on Hugging Face. Use a GPU pod for anything bigger, even a cheap one. Choose the GPU that costs least for the whole run, setup included, among those that fit the model, starting from the advice in the `compute` skill. If your first choice is out of stock, try several other types and data centres before falling back to CPU.

Use whichever libraries suit the work, and add any the repo lacks with `uv add`. Write code that makes good use of the machine from the start:

- **Batch the work.** Train seeds and conditions together where you can, instead of looping over them, and keep inner loops vectorised.
- **Keep data where it's used.** Moving memory is often the real cost. On a GPU, avoid `.item()`, `.cpu()`, NumPy conversions and printing inside loops, because each one makes the program wait for the GPU. Avoid needless copies and dtype conversions, and write into preallocated outputs.
- **Turn on the settings that cost little or nothing.** Examples are `torch.set_float32_matmul_precision("high")`, bf16 autocast, inference mode for forward passes, `torch.compile` or `jax.jit` for code that runs many times, and data loaders with workers and pinned memory. Lower precision can push a result past a tight tolerance, so say in the plan which settings you use.

## 4. Write the plan

Write the plan in the copy of `main`, as `experiments/<id>/README.md` with `status: planned`, before any code runs on the experiment's data. A plan written afterwards can't show what was expected. The format is in the `record` skill.

Every plan covers:

- **The question** and why it's worth asking now.
- **The method.** Say what is held fixed, what varies, what it runs on, how hyperparameters and thresholds are chosen, and what each repeat changes. Include where it runs, how long it should take, and the estimated and worst-case cost.
- **The exact inputs.** Give the model and tokenizer revisions, and the dataset's revision or a hash of its contents, because our own commit doesn't pin what gets downloaded.

### When testing a hypothesis

Add these to the plan:

- **The prediction**, written so that it can clearly fail, with the result that would change the user's mind.
- **How the answer will be decided.** Name the main metric and the rule that turns it into an answer, allowing for noise. Make choices on the development split and score the test split once, at the end. Split by whatever the items share, such as a prompt, template, scenario or generation batch, so that near-duplicates stay on the same side. Say how many seeds there are, use intervals that resample the items as well as the seeds, and give the smallest difference the run could detect.
- **What each result will be compared with**, all on the same data: the score from doing nothing, the score of something trivial, the best score reachable, and the established method if there is one. If one of these doesn't exist, say so. Controls such as shuffled labels are arms of the real run. If the pipeline or model is new, include an arm that reproduces a number already known.
- **The strongest alternative explanation** of the result you expect, for each arm, with the check that tests it and what the check would leave unresolved.

Interpretability experiments usually need some particular checks:

- Look for surface cues and leaks in the data, using a control set, an out-of-distribution set, and a random-direction or control-task baseline.
- Confirm that the model actually shows the behaviour being probed on a sample of these prompts, and report how often. A dataset's label says what the prompt was meant to produce, not what the model did.
- Before claiming that the model uses something, intervene on it. A direction can be decodable and still go unused. Compare ablation or steering with a random direction of the same norm at the same place, at several strengths, and check for damage on unrelated text. Say which ablation you use, preferring mean over zero ablation where possible.
- Name the lens, because the results depend on which one it is.

### When looking for a hypothesis

Add these to the plan:

- What data you'll gather, and which slices and views you expect to look at.
- A held-out portion that nobody looks at, kept for the test that would follow.
- A random control shown in the same views, so that patterns can be compared with what noise looks like there.
- A limit on how many slices you'll look at. Count them all, including the uninteresting ones, so that each pattern can be reported with how many things were checked before it stood out.

### What to leave out, and what can change later

Leave out the fields that need results: `answer`, `held`, `how`, `commit`, `results` and `cost_usd`. In the thread, add `experiment: <id>` to the experiment's Next entry, which stays `state: open` until the run starts. A new thread begins with only `id`, `title` and `next`. Add any new term to the glossary.

**The prediction and the decision rule are frozen as soon as anything has run on the experiment's data, including the tiny run.** Before then you can amend the whole plan. After the tiny run and before the real one, you can still amend two things: cost and timing, and a check that failed because it was badly written and not because the code was wrong. For example, a known-answer check should compare with the answer on the same sample, because sampling noise alone can break a tolerance set against an exact value.

Record each amendment as a dated line in the front matter's `amended` list, edit the plan to match, and push both to `main` together. After the real run, leave the plan as it was. Report any corrected check beside the planned one, and say in the write-up where the run departed from the plan.

## 5. Put the plan on `main`

Build a preview of the notebook to catch format errors, as the `record` skill describes. Stage the files by path, and check with `git diff --cached --stat origin/main` that you're only pushing files `CLAUDE.md` allows straight onto `main`. Commit, push with `git push origin HEAD:main`, and publish the notebook. The time of this commit is the evidence that the prediction came first, so don't run an experiment whose plan isn't on `main`.

If the push is rejected because `main` has moved, fetch, rebase onto `origin/main`, check again that nobody else has planned the same experiment, and push again. Never force-push `main`. If the push is refused outright, stop and tell the user.

## 6. Ask before spending much

You can go ahead without asking when the experiment's worst case is under $5. That means everything it has spent so far, plus the worst case of every launch it still needs. A run in the session costs nothing, so it never needs a yes. The formulas for a pod's worst case are in the pod reference.

**Ask first if any of these is true:**

- The worst case is $5 or more.
- Two launches have already failed, and this would be another. A launch failed if it created a pod and didn't deliver usable results.
- The launch would take the day over the budget in `CLAUDE.md`.

To ask, send a push notification with the question, the most you might spend (the plan's worst case plus one relaunch) and a link to the plan on GitHub, then end the turn. Only the user's reply in this session counts as a yes. A PR comment doesn't, because code running on a pod can post comments from the user's account. A yes covers spending up to the amount you asked for, so you only need to ask again to go over it.

If the user says no and nothing has been launched, abandon the experiment as described at the end of *Write it up*. If they suggest a change, such as a cheaper GPU or fewer seeds, amend the plan and come back to this step.

## 7. Open a branch and a pull request

Give each experiment its own branch, `claude/<experiment-id>`, taken from `main`. If it needs code from another experiment whose PR hasn't merged yet, branch from that one instead, and say in the PR description which PR has to merge first.

Open a draft PR with the first code commit, before creating any pod, and make sure this session is subscribed to it. The description explains the question in plain words and holds the launch log, which lists every run, including those in the session. Give each run's id, where it ran, its worst-case cost, how it ended and what it cost.

## 8. Try it on a tiny run

First run a tiny version that takes about a minute at most, in the session where possible. Use a few examples, one seed, a small model, and the fewest conditions that still exercise every code path, arm and control. Take the examples from the training or development split, or make them up. Never use the test split or an exploration's held-out portion.

The tiny run shows that the code works. It says nothing about the result. Check that:

- it runs from start to finish, its outputs have the right shapes and ranges, and every file it should write is there;
- a case with a known answer gets that answer;
- 10 to 20 raw items look right when you read their inputs and outputs yourself. An item is whatever the result is made of, such as a prompt and its response, a synthetic input or a trained model;
- for activations, the token positions and chat template are right, attaching the hooks doesn't change the model's outputs, the lens at the final layer reproduces the model's own output, and the splits follow the plan.

Check the token positions and chat template with the real model's tokenizer, which loads without the weights. Fetch the real model's `config.json` to confirm you have access, and stop if it's refused. If the real run uses a different model or machine, have it begin with the same checks on a few examples and stop itself if one fails.

### Work out how long the real run will take

Time the tiny run and scale it up by steps, seeds, conditions and model size. Estimate peak memory in the same way, because a run that goes through several large models can run out of memory near the end. The estimate only carries over when the model and machine are the same.

If the real run would compute for more than about ten minutes on CPU, make it smaller or move it to a GPU before launching. You could use fewer steps where the loss has already levelled off, a smaller batch, or fewer conditions. If you need to know how many steps training takes, find out with a short separate run on the slowest condition alone. Record the change as an amendment, leaving the prediction and decision rule as they are.

Only optimise what a profile shows is taking most of the time, and stop once the run is short enough. Ten minutes spent speeding up something that isn't the bottleneck costs more than it saves.

Then work out the cost again, and go back to *Ask before spending much* if it now needs a yes.

Commit and push the code and its config (`configs/<experiment-id>.yaml`) before the real run, so that the result comes from a known commit and can be rerun.

## 9. Run it

Give every real run an id of the form `claude-<slug>-<n>`, where `n` counts the launches. For a pod, follow the pod reference for launching, checking and collecting the run.

A run in the session writes to an output folder and uploads it to the results dataset under `runs/<id>/`. Commit only small summaries. If you expect it to take more than ten minutes, mark the experiment as running on `main` when it starts and publish the notebook: set `status: running`, the `started` date and `pr`, and `state: running` on its Next entry. A shorter run can stay `planned` until the write-up.

Wherever it runs, save results as each condition finishes, so that an interruption loses little. Save each item's score, prediction or activation summary under a stable item id, along with the config, seed and commit. The checks and examples in the write-up depend on them.

**Take a first look early.** Order the run so that the known-answer case and the controls finish first, on development data, and look at them while the rest runs. Keep test results unseen until the final evaluation. Stop the run only if the implementation is broken or it can't finish in time. Signs of that are NaNs, wrong shapes, a failed known-answer check, or a control that can't be right, such as shuffled labels scoring well above chance. A result at chance, or a baseline that beats everything, may well be the answer, so it isn't a reason to stop.

If you do stop, fix the code, repeat the tiny run, check the cost again, relaunch under a new id, and mention the relaunch in the write-up.

## 10. Write it up

Merge `origin/main` into the branch first, because pushing the plan and status moved it. If there are conflicts, take `main`'s version of the plan and never edit the prediction. In the thread, keep every Next entry from both sides, along with the branch's findings and History. Build a preview before committing the merge.

Then follow the `record` skill to write the result and its figures into the experiment's file, and to update the thread's findings and History. Fill in `status: done`, `answer`, `commit` (the one that ran), `results`, `cost_usd` (the total from the launch log) and `rerun`.

For a test:

- The verdict is whatever the plan's decision rule gives. If the rule now looks wrong, say so in the caveats and leave the verdict alone.
- The answer opens with Yes, No, Partly or No answer. Use No answer when the run couldn't tell.
- `held` says whether the prediction held (`true`, `false`, or `partly` when its parts came out differently) and `how` explains it. For No answer, leave `held` out and say why in `how`.
- Check that `prediction.text` and `written` still match the plan's commit on `main`.
- A pattern you noticed that the test wasn't designed to check goes in Next as a lead. It isn't a finding.

Then update the thread's Next. Remove the experiment's own entry if the result answers it, or reopen it without the experiment if it doesn't. Add the follow-ups the result suggests, the most valuable first, each with its `action`, its cost and what it `settles`.

Build the notebook from the branch to check it, push, mark the PR ready for review, and publish the Drafts page.

**If the experiment is abandoned before anything was launched**, record that on `main`: set `status: abandoned`, give a one-line `answer` saying why, and take the experiment off its Next entry. If anything was launched, write it up through the PR like any other experiment. A failed run that leaves no record is likely to be run again.

## 11. Show it to the user and revise it

Check that no `claude-` pod, endpoint or volume from this experiment is still there. Then send a push notification and end the turn with a short message: what the result was and how far to trust it, links to the Drafts page and the PR, and what you'd do next.

The user will often come back with changes, either in this session or as comments on the Drafts page, which you can read with the artifact comment tools. For each round, commit, push, publish the Drafts page, and say briefly what changed. The PR stays ready throughout, and the user merges it when they're happy.

When revisions are quick, it's easy to tune an analysis towards a result without noticing, so keep to these rules:

- You can freely change the presentation: the wording, the figures, and which computed numbers are shown together. *Redrawing figures* in the `record` skill sets the limits.
- A new metric, slice, threshold or exclusion is a departure from the plan. Say so in the write-up, and in explore mode count it towards the plan's limit on slices.
- The prediction, the decision rule and the verdict never change, whatever a later view of the same data suggests.
- Feedback isn't permission to spend. A request that needs a new launch goes back through *Ask before spending much*.

When the PR merges, publish the notebook and the Drafts page. Don't start the next experiment until the user chooses it.
