---
name: council
description: Get independent opinions from multiple model families (Opus, Fable, Gemini Neon, and GPT Sol/Astra), then weigh their findings. Use when the user says "council" or asks what other models think, including as soon as a council is planned for later in the task.
argument-hint: "[what to judge: screenshots, options, a plan, a diff]"
---

# /council

Collect independent judgements from multiple model families on the same inputs, verify their claims against the real artifact, and weigh what holds up.

Spend a council where one model is near its edge: UI taste, a risky plan, competing options, or a tricky diff. Skip it on routine changes. On a diff, it is an extra opinion asked for on purpose, never part of the repo's own code review.

## The judges

Launch every active judge in parallel in the background at the **same effort level** (Gemini and GPT go up to `xhigh`):

- **Opus:** a fresh `Agent` with `model: opus` and `effort: <level>`.
- **Fable:** a fresh `Agent` with `model: fable` and `effort: <level>`.
- **Gemini (Neon):** `python3 <this skill>/scripts/gemini_agent.py --prompt PROMPT --out DIR --effort <level> [IMAGE ...]`.
- **GPT (Sol or Astra) — currently inactive:** `python3 <this skill>/scripts/codex_agent.py --prompt PROMPT --out DIR --effort <level> [IMAGE ...]`. Skip GPT and Codex sign-in while on the ChatGPT free tier (which only offers Lunar); re-enable when the user says Sol or Astra access is back.

Read each runner script's docstring for `--cwd`, exit codes, and cost before the first call. Opus and Fable are both Claude models, so Gemini Neon (and GPT when active) provide the independent families.

**Never substitute or downgrade.** If a frontier judge is unavailable or out of quota, skip that judge and report it beside the result. Never drop down to weaker tiers such as Gemini Hydrogen, GPT Lunar, Sonnet, or Haiku, and never invent a missing judge's answer.

## 1. Check sign-ins first

Do this as soon as a council is in view, including one planned for later in the task, named in a spec, or part of a `/hill-climb`, while the user is still present.

Check each active external judge (`agy models` in an empty folder; `codex login status` when GPT is active). If an active CLI is missing or not signed in, read [references/sign-in.md](references/sign-in.md): Gemini signs in through the `council_signin` tool, which shows the user a card, and Codex through a message from `scripts/format_signin.py`. Then end your turn so the user can act. A link written mid-turn may never reach them.

## 2. Build one isolated prompt

Independence is what makes agreement meaningful. Every judge gets the **same self-contained prompt** and asks for the **same reply shape** so answers sit side by side.

- **Do not rely on `CLAUDE.md`.** Claude judges see the repo's `CLAUDE.md` files while GPT and Gemini do not. Copy anything all judges must know into the prompt.
- **Keep judges isolated.** GPT and Gemini runners start in an empty folder. For Claude judges, put the prompt and inputs in a clean folder holding nothing else and launch each with the same short kickoff: read that prompt file, look at nothing else (or the repo read-only for a plan or diff), and change nothing.
- **Keep climb state and prior answers out of reach.** Never place earlier answers or hill-climb state where judges can read them, and never name those paths in the prompt.
- **Never include in the independent round:** the target score, earlier scores, what another judge said, or your hypothesis. A known goal inflates scores, and an agent handed your hypothesis tends to confirm it.

Include in every prompt: what the thing is, who it is for, what to ignore, and the fixed points (closed choices with their reasons, plus the user's own calls). Then add what the task needs:

- **UI screenshots:**
  - Say who uses each page and how often, and copy the repo's **house wording rule verbatim** if it has one (otherwise judges read the app as first-time visitors and flag house terms as jargon).
  - Give scoring categories with scale anchors, and require the page, element, and a concrete fix for every non-top score.
  - Capture fair screenshots (using the repo's own capture script where it has one):
    - Reset data before every capture, because a capture that types into a page changes what the next one starts from.
    - Emulate touch phones (`has_touch` and `is_mobile`). At phone width a desktop browser draws mouse sizes, so judges mark down 44px touch targets drawn at 24px.
    - Use a realistic seeded or route-mocked state.
    - Split tall pages into uniquely named legible images (the runners refuse duplicate names).
    - Add close-ups and a measured audit (computed sizes, gaps, colours) for fine details, because whole-page screenshots hide small problems. In a climb, decide these before the baseline.
  - In a climb, include a neutral list of changes since the last capture to check for regressions. Never say which finding a change answers, or that it is better.
- **Options:** each option side by side on the same inputs.
- **Plan:** the plan and the code it touches.
- **Diff:** the diff, the repo read-only, and the governing `CLAUDE.md` files.

## 3. Run and collect

Launch all active judges in parallel. Check exit codes and `meta.json` from the GPT and Gemini runners (see their docstrings for what codes 1–5 mean); treat a failed or unverified run as not run rather than reading `reply.rejected.md`.

## 4. Weigh and act

- **Agreement is evidence, not an order.** Cross-family agreement (GPT and Gemini together, or either with a Claude judge) outweighs Opus and Fable alone.
- **Verify every claim against the real thing** before acting. Judges misread sizes and states in screenshots and misread code.
- **Take persistent single-judge doubts seriously.** If one judge raises the same concern across rounds with no one agreeing, inspect it instead of outvoting it.
- **Run a debate round only after the independent round**, and only on disagreements that would change what gets built. Talking first anchors the judges on each other, so the independent round stays the record. Start a fresh call per judge with its own answer, the others' reasons (never their scores), and the same inputs. A concern that survives debate is worth acting on; one dropped out of deference is not real agreement.
- **Check design intent before changing anything.** Look at comments, `CLAUDE.md`, design docs, and git history to see whether something was built that way on purpose. Keep the purpose and add it as a fixed point with its reason.
- **Hold scope.** Decline suggestions outside what the user asked for and note why.

## 5. Report

Outside a `/hill-climb`, report what the judges agreed on, any material disagreements, which judges did not run (if any), and what you recommend doing. Change files only if the user asked you to.
