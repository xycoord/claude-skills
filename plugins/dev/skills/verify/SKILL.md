---
name: verify
description: Verify a web UI change in a real browser before handing it over — start the app on sample data, walk the changed user workflow with Playwright, inspect screenshots, fix issues, and hand over proof screenshots. Use whenever a change alters web UI (or before changing existing UI); defer to a repo's own verify skill if present.
---

# /verify

**First:** check `<root>/.claude/skills/verify/SKILL.md` (`<root>` is `git rev-parse --show-toplevel` in the checkout being changed). If it exists, follow it and stop reading this file. Not a browser app (CLI, TUI, desktop app)? Use the built-in `run` skill or run the real command and show its output instead.

Before handing over a web UI change, use it yourself in a real browser against the running app and inspect what users will see. Unit and integration tests stay the repo's checks' job.

**Report-only mode** (such as when launched alongside `/pr-review`): make no edits, commits, or branch switches, record findings in Step 3 without fixing them, skip `SendUserFile`, and return findings plus screenshot paths.

## 1. Start the app

Find how the repo runs locally in this order: `.claude/scripts/`, `scripts/`, root `CLAUDE.md`, `README`, then `Makefile`, `package.json` (`dev`, `start`), or Docker Compose. Prefer the dev server so edit-and-rerun is fast.

- **Run in the background** (`run_in_background`) and read its output for the actual listening port. Confirm the app is genuinely usable, not just that a port answers while migrations or startup scripts are still running.
- **Check the server is still yours before every run.** Containers restart; confirm the server process you started from this checkout is still alive (not something else on that port) and restart it if not.
- **Sample data only.** Use the repo's seed or fixtures. Never point at production data or trigger real writes to outside services: turn live writes off, enable sandbox/test modes, and omit live credentials.
- **Blocked from starting it?** Start missing local services (database, cache) where you can; missing secrets cannot be invented. Try for a few minutes, then report plainly what blocked startup and what remains unverified. Never claim a UI change was verified when it was not.
- **Preview port:** call `report_preview_port` (where available) only when the user may want to open the app themselves.

**Before baseline:** when changing existing UI or fixing a UI bug, run the check *before* editing to capture the baseline or reproduce the failure. If edits are already made, capture "before" from a temporary `git worktree` of `origin/<base>` running on another port (never stash or switch branches in this checkout), or report the "before" missing if impractical.

## 2. Run a re-runnable Playwright check

Write a short check script in the scratchpad importing `scripts/harness.py` (see its docstring). It automatically runs desktop light mode (1280×800) and touch-emulated phone mode (`has_touch` and `is_mobile` at 390×844 so `(pointer: coarse)` and touch targets render accurately, dark mode by default or `phone_scheme="light"` if the app has no dark mode), sets scale factor (`handover=True` for 2× handover shots), and captures `console.error`, `pageerror`, `requestfailed`, and HTTP ≥ 400 responses as findings.

Run it with `python3` in a cloud container (Playwright is preinstalled — do not reinstall it), or `uv run --with playwright python` locally. Save screenshots under `/tmp/verify-shots/<slug>/` so they sit outside the repo and scratchpad and survive teardown.

- **Set up the real scenario** through the app's API, seed command, or database (awkward record, empty list, long name) using distinctive names so earlier runs do not confuse this one.
- **Sign in as the real user role** (a plain user rather than an admin when that is who hits the change; check the repo's seed or docs for test logins).
- **Drive the real user path** with stable selectors (ARIA roles/labels, data attributes, routes) rather than coordinates or internal shortcuts. Test awkward values, empty states, errors, long text, and undo — not just the happy path. Verify persistence and side effects (such as reloading the page or checking the saved record), not just optimistic UI state.
- **Never weaken the check to make it pass.** Fix the bug or report the gap honestly.

## 3. Look and fix

Open every screenshot with the `Read` tool and inspect it against the repo's UI conventions (`CLAUDE.md` or any active design skill): clarity at a glance, clipping, crowding, alignment, dark-mode contrast, phone usability, and plain user-facing wording. Treat any runtime errors printed by `harness.py` as findings too.

Outside report-only mode, fix what you find and re-run the same script until nothing remains that you would expect the user to point out.

## 4. Hand over and clean up

- **Normal run:** send the few screenshots that show the change best (`SendUserFile` where available, else their `/tmp/verify-shots/<slug>/...` paths), name which files are best for `/pr-review` to put on the PR, list the steps checked (one line each), and note anything seen and deliberately left or anything unverified.
- **Clean up safely:** stop only the server processes you started (never kill by process name), remove any temporary "before" worktree, and leave `/tmp/verify-shots/<slug>/` intact on disk so the proof screenshots survive teardown.
