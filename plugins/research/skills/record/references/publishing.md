# Checking and publishing the notebook

The notebook is built from the research repo's files by `scripts/build_notebook.py` in the `record` skill's folder. **Never edit the page by hand**, because the next build would overwrite the edit. Change the files and rebuild.

## Checking the files

Before pushing a change to the notebook's files, build a preview from your checkout:

```bash
uv run <record skill>/scripts/build_notebook.py <repo> -o <scratchpad>/notebook.html
```

Fix every error, and look at the warnings too, because each one is something a reader would miss.

## Pushing to `main`

Everything about an experiment goes straight to `main`, within the limits in the research repo's `CLAUDE.md`. Make each change in a separate copy of `main`, so it never mixes with unfinished work on an experiment's branch. Create it once:

```bash
git worktree add --detach <scratchpad>/main origin/main
```

If git says the path is registered but missing, run `git worktree prune` first. Another session may have pushed since you last looked, so run `git fetch` and `git checkout --detach origin/main` in it before each use.

Build a preview, stage the files by path, and check with `git diff --cached --stat origin/main` that you're only pushing what `CLAUDE.md` allows. Commit, push with `git push origin HEAD:main`, and publish the notebook. If `main` has moved, fetch, rebase onto `origin/main`, check that nobody else has planned the same experiment, and push again. Never force-push `main`. If the push is refused outright, stop and tell the user.

## Merging a finished experiment

Write the result up on the experiment's branch. Pushing the plan and status has moved `main`, so merge `origin/main` into the branch first. If there are conflicts, take `main`'s version of the plan and never edit the prediction. In the thread, keep `main`'s findings and History, and every Next entry that's still open on either side. If a finding changed, check that *If accepted* still fits it.

Push the branch, then merge it from the copy of `main` with `git merge --no-ff origin/<branch>`, check it and push as above. If `main` has moved, start again from the new `origin/main` and don't rebase. Don't squash it either, because the write-up names the exact commit that ran.

## Publishing

Publish the notebook whenever a change to its files reaches `main`. The session that pushed does this. When several pushes come within a few minutes of each other, publish once, after the last.

Bring a checkout of `main` up to date, and build with `--publish`:

```bash
uv run <record skill>/scripts/build_notebook.py <repo> -o <scratchpad>/notebook.html --publish
```

`--publish` refuses to build unless the checkout is clean and matches `origin/main`. A build without it is marked as a preview, so never publish one.

The address is `artifact` in `notebook.yaml`. First fetch the live artifact's current version with whichever artifact tools the session has, because a publish has to name or have read the version it replaces. Then publish the built file to the same address. Send the file from disk where the tools allow it, and don't read the whole live page, because it's too big to pass through the conversation. If the publish is refused because another session got there first, build again from the latest `main` and retry.

If the address is missing from `notebook.yaml`, tell the user. Don't create a new page, because another session might do the same and leave two.

### Checking that the notebook is up to date

A session can end before it publishes, which leaves the notebook behind `main`. Check for this at the start of an experiment. The second line of the built page is `<meta name="notebook-commit" content="…">`, which gives the commit it was built from. The live page has a couple of extra lines above that, so read its first ten lines to find it, then run:

```bash
git fetch origin main && git diff --quiet <that commit> origin/main -- threads experiments glossary.yaml notebook.yaml
```

If that reports a difference, or the commit is missing or empty, publish the notebook.

## The build script

The comments at the top of `scripts/build_notebook.py` explain its options and where it finds the design kit. `tests/sample-repo/` is a made-up research repo for testing it, and none of it is real research. After changing how reviews are handled, run `uv run <record skill>/tests/test_review.py`.
