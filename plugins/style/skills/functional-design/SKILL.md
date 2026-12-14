---
name: functional-design
description: Logan's default look for working pages (artifacts, reports, dashboards, internal tools, notebooks, mock-ups) when a project has no design system of its own. Read before designing or restyling a page; a project's own design system or brand guide always wins.
---

# Functional design

Default look for working pages: calm, clear, and restrained — neither flashy nor raw HTML. Every choice is deliberate: anything that does not help the user read, check, or act is left out. Restraint is what makes emphasis and colour coding work on a plain white page.

**Precedence:** a project's own design system or brand guide always wins. For Artifacts, the `artifact-design` page contract still applies and this skill decides the look wherever it leaves a choice, overriding any guidance that asks for a bold or distinctive editorial aesthetic (avoid Claude's cream-background, serif, terracotta look).

## 1. Start from the kit

Paste `references/base.css` and `references/base.js` into the page (`references/charts.js` for charts, plus `references/interp.js` after it for model internals), follow `references/example.html` patterns, and add only what the page needs. The kit sets fonts (Albert Sans with Figtree digits, Fira Code for code/IDs/tokens — pages never substitute other font families), palette tokens, sizes, margin layout, and disclosures, and `scripts/check.py` enforces mechanical rules (plain white background, contrast, ≥13px type, no cards/shadows/gradients/pills/tinted panels/uppercase labels/middle dots/link arrows/emoji, no phone horizontal overflow). Keep the kit's tokens as defined.

## 2. Show what matters first

- **Lead with the point:** open a results page with the answer, a status page with whether anything needs the user, and a tool with the primary action.
- **Fixed order on results pages:** answer, then what was compared and how data was built (diagram or table before results so colour keys introduce the charts), then result charts, method, checks, examples, confidence and caveats, and what to try next. Keep this order even if a brief lists items differently.
- **Keep verification visible; tuck bookkeeping away.** Checking is the hard part of the work, so everything that lets the user check a result or recommendation stays visible: method, references, checks, examples, assumptions, and dated prices or sources. Move bookkeeping the question isn't about (IDs, run names, raw config, costs unless costs are the subject) into one remembered disclosure at the end ("Code, data and records").
- **Say each fact once.** An opening answer may state a figure that a later section explains, but nothing else repeats it. Give one timestamp near the top when data was read together ("As of 18 Nov 14:20").
- **Needs you:** when something needs the user, open with "Needs you" in the margin (`--crit`), one sentence saying what is wrong and what it costs, one action link, and matching header status. When nothing needs them, say so with the check time.

## 3. Layout, lists, and colour judgement

- **Two widths only:** 640px text measure inside `.mc`, or full width with `.bleed` (captions stay 640px). Avoid big "stat tiles" (a sentence starting with the number says more) and decorative icons.
- **Labels and headings:** give a section either a plain-word margin label (`.ml`) or a heading, never both. Write specific titles ("Which layer gives the best probe?", not "Results").
- **Header bar and back navigation:** include `.top` only when a page has tabs or a live status; omit it on standalone pages. Artifacts have no back button, so always show a way back at the top (history back with parent fallback), and prefer hash views inside one page over separate files.
- **Colour carries meaning only:** `--accent` teal means interactive; status colours (`--good`, `--warn-ink`, `--crit`) go only on a status word that says the same thing (or on something that is itself a status, such as money wasted on a pod left running); colour coding uses `--s1` through `--s8` in order, keeping each item's colour identical across charts, tables, and diagrams (shown via `.sw` dot outside charts). Pale slots (`--s3`, `--s4`, `--s5`) must also carry a direct label or value table. Leave out decorative colour.
- **Lists and actions:** a list is all links or none; each linked row is one clickable target (`a.item`, never a second link inside a row). A one-word verdict may open a row in bold (`**No.** AUROC 0.54...`), coloured warning/critical only on problems; never open sentences with labels like "Next:" or "Cost:". Use at most one button-styled action per page (all other actions are links). Update live on input unless sending data externally. Explain empty states ("No jobs since 12 Nov"), and keep showing stale figures with their age if a refresh fails.

## 4. Charts, diagrams, and views of model internals

- **Charts:** use `references/charts.js` (`references/charts.html` shows usage) for dots with ranges, line trends, stacked bars, and two-class distributions. For other chart types, load the `dataviz` skill using this kit's series, status, and background tokens. Every main chart must show the reference that gives its number meaning on the same scale, because a number alone cannot tell whether it is good: for an experiment, chance as a dashed line, trivial baselines, and a skyline under "References"; for other pages, last week's average, the free option, or the budget (if the reference doesn't exist, say so under the chart). Titles state what is measured against what; captions give `n` and what marks/ranges mean. Sort categories best-first, except side-by-side charts where each item keeps one row order (`keepOrder`).
- **Diagrams:** use a diagram when structure branches, joins, or loops (use a list for plain sequences), and pair with a table when comparing attributes. Put key numbers inside boxes, use `svg.diagram` with `.sw` colour dots (no coloured stripes on box edges) inside `.tablewrap` at natural size, and load `artifact-diagramming` for drawing mechanics.
- **Views of model internals:** use `references/interp.js` (`references/interp.html`) for token highlights, top-activating examples, layer×token heatmaps, lens explorers, and attribution graphs; prototype novel views on real data and iterate before adding them to the kit. Expect to need views nobody has designed yet, so these principles matter more than the list of existing views:
  - Name the unit (token, feature, head, layer) — it decides the layout.
  - Encode signed values from blue through the page colour to red (`--div-neg` to `--div-pos`) and magnitudes from the page colour to violet (`--seq`) so magnitudes are never confused with one side of a signed value; include a key and exact values on hover/focus.
  - Use one shared scale across views shown together.
  - Over text, tint backgrounds lightly behind ink-coloured words so text stays readable.
  - Set tokens shown as units in monospace (`IV.tok()` / `.tok`, keeping leading spaces inside without visible space marks); keep running text in body font.
  - Keep raw data one step away from every mark, and mark value-tinted containers `data-viz` so `check.py` exempts them.

## 5. Words and verification

Follow Logan's Clear writing style (in a subagent without it, read `~/.claude/output-styles/clear.md` first), use consistent names, and put dates on time-bound words ("running", "now", "yet").

Design for a laptop desktop (let the kit handle phone fit without extra phone-only layout work). Before calling a page done:

```bash
uv run --with playwright python <this skill>/scripts/check.py page.html --shots /tmp/shots
```

Fix every failure, then inspect the 1280px light and dark screenshots yourself (glance at the phone shot only for breakage) and verify hover, focus, and disclosures work. When the user corrects a page's look, record the correction and its reason here — and add a check to `check.py` if a program can catch it.
