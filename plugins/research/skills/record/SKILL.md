---
name: record
description: Write up research in the notebook and publish it, covering the files that hold experiments and threads, how to write them, and the published Notebook and Drafts pages. Use when writing up an experiment (planned, running or finished), when a result changes a thread, when starting a new research question, when redrawing a figure of existing results, after pushing to a pull request that changes the notebook's files, and after such a change reaches main.
---

# Recording research

Research is written as files in the research repo, and two web pages are built from those files by `scripts/build_notebook.py`, beside this file:

- The notebook shows what's on `main`.
- Drafts shows each open pull request as the notebook would look once it merges. The user reviews work there, so a result is accepted when its PR merges, not when it's first seen.

**Never edit either page by hand**, because the next build would overwrite the edit. Change the files and rebuild.

## What goes where

Write each fact once, in the file that owns it.

An experiment (`experiments/<id>/README.md`, with its figures in `figs/`) is the record of one run: why it was run, what was compared, the result, the method, the checks and the examples. Start it when the run is planned, update it as the run progresses, and finish it when the run ends. It can change with the user's feedback until its PR merges. After that, only two things change: figures can be redrawn, and a dated `since` line can be added when later work changes how it reads and the thread's History doesn't already say so.

A thread (`threads/<id>.md`) is one research question. It holds the current findings, Next (what's running, open questions, leads and parked ideas) and History (how beliefs changed, and which run changed them). Update it whenever a run changes what we believe or what to do next.

The home page, the Next view, the list of runs in History, search and the links between pages are all generated, so don't write them anywhere.

An experiment either tests a prediction (`mode: test`) or looks for patterns (`mode: explore`). **Only a test can produce a finding.** Exploring produces leads, which go in the thread's Next with `lead: true` and `from: <experiment>` until a test confirms or rejects them.

## How to write it

Read both of these before writing anything for the notebook:

- [references/writing-rules.md](references/writing-rules.md) says what makes a write-up easy to understand and to check, with examples of each kind of experiment. Follow the principles without copying the examples' wording.
- [references/format.md](references/format.md) is the file format. Follow it exactly, because the build reads it field by field. Quote prose fields in the front matter or write them as block scalars (`>-`), since YAML reads an unquoted `answer: No` as false.

Use the names in the research repo's `glossary.yaml`, with one name for each thing. If a new name for something turns up, add it as a synonym so that search finds it.

The prose follows the user's Clear style (`~/.claude/output-styles/clear.md`), like your messages to them. A write-up is read weeks later by someone who no longer has the details in mind, so write full sentences and explain a measure where it first appears.

The pages take their look from `style:functional-design`, through the build script. Show each result in whichever form makes it clearest. If one of the design kit's charts fits, a figure is just the arguments to that chart, and the comments in `charts.js` and `interp.js` explain them. If none fits, write a custom view, following the design skill's principles. `format.md` explains how.

## Redrawing figures

When the user wants a clearer or different view of a result already in the record, you can redraw its figure without a new experiment. A redraw only changes how existing numbers are shown, such as the type of chart, the layout, the labels and colours, or which numbers sit side by side. It needs no plan, tiny run or launch log.

- Work on the experiment's own branch if its PR is still open. Otherwise use a branch named `claude/fig-<slug>` with its own PR, which can cover several experiments. Push each version and publish the Drafts page so the user can see it.
- Change the text only where it describes the figure, such as in a caption.
- Make sure the result still reads the same. Don't drop a condition, baseline, control or error bar that it depends on, or change a scale in a way that changes what the figure seems to say. If the user asks for something that would, tell them, and ask how they'd like it recorded.
- If the figure needs a number the record doesn't have, such as a new metric, slice or threshold, that's a new analysis, and the `experiment` skill applies.

## Checking the files

Before pushing a change to the notebook's files, build a preview from your branch:

```bash
uv run <this skill>/scripts/build_notebook.py <repo> -o <scratchpad>/notebook.html
```

The build stops on anything it can't show, such as a finding that cites an experiment that doesn't exist, and names the file. Fix every error, and look at the warnings too, because each one is something a reader would miss.

## Publishing

The addresses of both pages are in `notebook.yaml`, as `artifact` and `drafts`. Each page is rebuilt in full every time, so you never need to merge two versions. When several pushes come within a few minutes of each other, publish once, after the last.

To publish either page, first fetch the live artifact's current version with whichever artifact tools the session has, because a publish has to name or have read the version it replaces. Then publish the built file to the same address. Send the file from disk where the tools allow it, and don't read the whole live page, because it's too big to pass through the conversation. If the publish is refused because another session got there first, build again from the latest commits and retry. The rebuilt page includes both sessions' work.

If either address is ever missing from `notebook.yaml`, tell the user. Don't create a new page, because another session might do the same and leave two.

### The notebook

Publish the notebook whenever a change to its files reaches `main`. The session that owns the PR does this after the merge. When a plan or status is pushed straight to `main`, the session that pushed it publishes.

Bring a checkout of `main` up to date, and build with `--publish`:

```bash
uv run <this skill>/scripts/build_notebook.py <repo> -o <scratchpad>/notebook.html --publish
```

The `experiment` skill's separate copy of `main` works well for this. `--publish` refuses to build unless the checkout is clean and matches `origin/main`. A build without it is marked as a preview, so never publish one as the notebook.

### Drafts

Publish Drafts after opening a PR that changes the notebook's files, after each push to one, and after one merges or closes.

Push first, because the page is built from each branch on GitHub and not from your checkout. Then list the open PRs and build:

```bash
gh api 'repos/<owner>/<repo>/pulls?state=open&per_page=100' --jq '[.[] | {number, title, branch: .head.ref}]' > <scratchpad>/prs.json
```

```bash
uv run <this skill>/scripts/build_notebook.py <repo> -o <scratchpad>/drafts.html --drafts <scratchpad>/prs.json
```

Any checkout of the research repo will do, and the build leaves it as it was. PRs that don't change the notebook are left out, and a branch that can't be built is listed with its errors.

When you tell the user about a draft, give the address of the Drafts page and name the experiment or figure to look at.

### Checking that the notebook is up to date

A session can end before it publishes, which leaves the notebook behind `main`. Check for this at the start of an experiment and before publishing Drafts. The second line of the built page is `<meta name="notebook-commit" content="…">`, which gives the commit it was built from. It's empty on a preview or on Drafts. The live page has a couple of extra lines above that, so read its first ten lines to find it, then run:

```bash
git fetch origin main && git diff --quiet <that commit> origin/main -- threads experiments glossary.yaml notebook.yaml
```

If that reports a difference, or the commit is missing or empty, publish the notebook.

## The build script

`scripts/build_notebook.py` runs on its own with `uv`, and the comments at the top explain its options and where it finds the design kit. `tests/sample-repo/` is a made-up research repo for testing it. None of it is real research.
