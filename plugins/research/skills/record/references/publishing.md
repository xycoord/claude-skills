# Checking and publishing the notebook

Both pages are built from the research repo's files by `scripts/build_notebook.py` in the `record` skill's folder. **Never edit either page by hand**, because the next build would overwrite the edit. Change the files and rebuild.

## Checking the files

Before pushing a change to the notebook's files, build a preview from your checkout:

```bash
uv run <record skill>/scripts/build_notebook.py <repo> -o <scratchpad>/notebook.html
```

The build stops on anything it can't show and names the file. Fix every error, and look at the warnings too, because each one is something a reader would miss.

## Pushing a plan or status to `main`

Plans and status changes go straight to `main`, within the limits in the research repo's `CLAUDE.md`. Make them in a separate copy of `main`, so they never mix with the work on an experiment's branch. Create it once:

```bash
git worktree add --detach <scratchpad>/main origin/main
```

If git says the path is registered but missing, run `git worktree prune` first. Another session may have pushed since you last looked, so run `git fetch` and `git checkout --detach origin/main` in it before each use.

Build a preview, stage the files by path, and check with `git diff --cached --stat origin/main` that you're only pushing what `CLAUDE.md` allows. Commit, push with `git push origin HEAD:main`, and publish the notebook. If `main` has moved, fetch, rebase onto `origin/main`, check that nobody else has planned the same experiment, and push again. Never force-push `main`. If the push is refused outright, stop and tell the user.

## Bringing an experiment's branch up to date

Pushing the plan and status moves `main`, so merge `origin/main` into the branch before writing up the result. If there are conflicts, take `main`'s version of the plan and never edit the prediction. In the thread, keep every Next entry from both sides, along with the branch's findings and History.

A redrawn figure goes on the experiment's own branch if its PR is still open. Otherwise use a branch named `claude/fig-<slug>` with its own PR, which can cover several experiments.

## Publishing

The addresses of both pages are in `notebook.yaml`, as `artifact` and `drafts`. Each page is rebuilt in full every time, so you never need to merge two versions. When several pushes come within a few minutes of each other, publish once, after the last.

To publish either page, first fetch the live artifact's current version with whichever artifact tools the session has, because a publish has to name or have read the version it replaces. Then publish the built file to the same address. Send the file from disk where the tools allow it, and don't read the whole live page, because it's too big to pass through the conversation. If the publish is refused because another session got there first, build again from the latest commits and retry.

If either address is missing from `notebook.yaml`, tell the user. Don't create a new page, because another session might do the same and leave two.

### The notebook

Publish the notebook whenever a change to its files reaches `main`. After a merge, the session that owns the PR does this. After a direct push, the session that pushed does.

Bring a checkout of `main` up to date, and build with `--publish`:

```bash
uv run <record skill>/scripts/build_notebook.py <repo> -o <scratchpad>/notebook.html --publish
```

`--publish` refuses to build unless the checkout is clean and matches `origin/main`. A build without it is marked as a preview, so never publish one as the notebook.

### Drafts

Publish Drafts after opening a PR that changes the notebook's files, after each push to one, and after one merges or closes.

Push first, because the page is built from each branch on GitHub and not from your checkout. Then list the open PRs and build from any checkout of the research repo:

```bash
gh api 'repos/<owner>/<repo>/pulls?state=open&per_page=100' --jq '[.[] | {number, title, branch: .head.ref}]' > <scratchpad>/prs.json
```

```bash
uv run <record skill>/scripts/build_notebook.py <repo> -o <scratchpad>/drafts.html --drafts <scratchpad>/prs.json
```

PRs that don't change the notebook are left out, and a branch that can't be built is listed with its errors. When you tell the user about a draft, give the address of the page and name the experiment or figure to look at. They can comment on the page, and the artifact comment tools read those comments.

### Checking that the notebook is up to date

A session can end before it publishes, which leaves the notebook behind `main`. Check for this at the start of an experiment and before publishing Drafts. The second line of the built page is `<meta name="notebook-commit" content="…">`, which gives the commit it was built from. The live page has a couple of extra lines above that, so read its first ten lines to find it, then run:

```bash
git fetch origin main && git diff --quiet <that commit> origin/main -- threads experiments glossary.yaml notebook.yaml
```

If that reports a difference, or the commit is missing or empty, publish the notebook.

## The build script

The comments at the top of `scripts/build_notebook.py` explain its options and where it finds the design kit. `tests/sample-repo/` is a made-up research repo for testing it. None of it is real research.
