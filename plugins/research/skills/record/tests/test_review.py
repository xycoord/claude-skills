#!/usr/bin/env -S uv run --script
# /// script
# requires-python = ">=3.10"
# dependencies = ["pyyaml>=6", "markdown>=3.5"]
# ///
"""Checks how build_notebook.py treats reviewed and unreviewed results, on a copy of sample-repo with real commits.

    uv run plugins/research/skills/record/tests/test_review.py
"""
import re
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "scripts"))
import build_notebook as nb  # noqa: E402

SWEEP, LOOK = "E-2026-11-12-agg-sweep", "E-2026-11-18-false-alarms"


class Review(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.root = (Path(self.tmp.name) / "repo").resolve()
        shutil.copytree(HERE / "sample-repo", self.root)
        self.git("init", "-q")
        self.commit()
        accepted = self.git("rev-parse", "--short", "HEAD")
        for f in self.root.glob("experiments/*/README.md"):
            f.write_text(re.sub(r"(reviewed: .*commit: )\w+", rf'\1"{accepted}"', f.read_text()))
        self.accepted = accepted

    def git(self, *args):
        return subprocess.run(["git", "-C", str(self.root), "-c", "user.name=t", "-c", "user.email=t@example.com", *args],
                              capture_output=True, text=True, check=True).stdout.strip()

    def commit(self):
        self.git("add", "-A")
        self.git("commit", "-qm", "x")

    def readme(self, exp):
        return self.root / "experiments" / exp / "README.md"

    def edit(self, path, old, new):
        s = path.read_text()
        self.assertIn(old, s)
        path.write_text(s.replace(old, new, 1))

    def build(self):
        data, _, p = nb.collect(self.root, {"publish": False})
        return ({e["id"]: e["review"] for e in data["experiments"]} if data else None), p.errors, p.warnings

    def test_accepted_and_unreviewed(self):
        states, errors, _ = self.build()
        self.assertEqual(errors, [])
        self.assertEqual(states[SWEEP], "reviewed")
        self.assertEqual(states[LOOK], "unreviewed")
        self.assertIsNone(states["E-2026-11-17-qwen-agg"])  # still running

    def test_answer_opening_with_a_verdict_is_warned_about_until_accepted(self):
        for exp in (SWEEP, LOOK):
            self.edit(self.readme(exp), "\nanswer: ", "\nanswer: Yes, by the rule. ")
        self.commit()
        accepted = self.git("rev-parse", "--short", "HEAD")
        self.edit(self.readme(SWEEP), f'commit: "{self.accepted}"', f'commit: "{accepted}"')
        warned = [w for w in self.build()[2] if "opens with a verdict" in w]
        self.assertEqual(len(warned), 1, warned)
        self.assertIn(LOOK, warned[0])

    def test_text_changed_after_acceptance_stops_a_finding_resting_on_it(self):
        self.edit(self.readme(SWEEP), "\n## Method\n", "\n## Method\n\nA new sentence.\n")
        states, errors, _ = self.build()
        self.assertIsNone(states)
        self.assertTrue(any("rests on " + SWEEP in e and "has changed since" in e for e in errors), errors)

    def test_front_matter_counts_as_text(self):
        self.edit(self.readme(SWEEP), "cost_usd:", "cost_usd: 99 #")
        self.assertTrue(any("has changed since" in e for e in self.build()[1]))

    def test_text_changed_with_nothing_resting_on_it_is_marked(self):
        self.edit(self.readme(LOOK), "\n---\n", f'\nreviewed: {{ date: 2026-11-19, commit: "{self.accepted}" }}\n---\n')
        self.edit(self.readme(LOOK), "61% of false alarms", "62% of false alarms")
        states, errors, _ = self.build()
        self.assertEqual((states or {}).get(LOOK), "text", errors)

    def test_redrawn_figure_is_marked_but_still_builds(self):
        fig = self.readme(SWEEP).parent / "figs" / "main.json"
        fig.write_text(fig.read_text() + "\n")
        states, errors, _ = self.build()
        self.assertEqual(errors, [])
        self.assertEqual(states[SWEEP], "figures")

    def test_added_figure_is_noticed(self):
        d = self.readme(SWEEP).parent / "figs"
        shutil.copy(d / "main.json", d / "extra.json")
        self.assertEqual(self.build()[0][SWEEP], "figures")

    def test_since_line_and_if_accepted_dont_change_the_review(self):
        self.edit(self.readme(SWEEP), "\nreviewed:", '\nsince:\n  - { date: 2026-11-20, line: "A later warning." }\nreviewed:')
        self.edit(self.readme(LOOK), "\n---\n", f'\nreviewed: {{ date: 2026-11-19, commit: "{self.accepted}" }}\n---\n')
        s = self.readme(LOOK).read_text()
        self.readme(LOOK).write_text(re.sub(r"## If accepted\n.*?(?=## Launch log)", "", s, flags=re.S))
        states, errors, _ = self.build()
        self.assertEqual(errors, [])
        self.assertEqual((states[SWEEP], states[LOOK]), ("reviewed", "reviewed"))

    def test_proposed_correction_is_marked_and_still_builds(self):
        self.edit(self.readme(SWEEP), "\n## Method\n", "\n## If accepted\n\nThe finding is retracted.\n\n## Method\n")
        states, errors, _ = self.build()
        self.assertEqual(errors, [])
        self.assertEqual(states[SWEEP], "correction")

    def test_finding_cant_rest_on_an_unreviewed_result(self):
        self.edit(self.root / "threads" / "transfer.md", "E-2026-11-16-transfer, role: original", f"{LOOK}, role: original")
        states, errors, _ = self.build()
        self.assertIsNone(states)
        self.assertTrue(any("rests on " + LOOK in e for e in errors), errors)

    def test_history_cant_record_an_unreviewed_result(self):
        self.edit(self.root / "threads" / "transfer.md", "{ experiment: E-2026-11-16-transfer, date: 2026-11-16, line:", f"{{ experiment: {LOOK}, date: 2026-11-18, line:")
        self.assertTrue(any("change of belief from " + LOOK in e for e in self.build()[1]))

    def test_accepted_commit_must_exist(self):
        self.edit(self.readme(SWEEP), self.accepted, "abcdef1")
        self.assertTrue(any("isn't in this branch's history" in e for e in self.build()[1]))

    def test_commit_left_behind_by_a_rebase_is_refused(self):
        self.commit()
        self.edit(self.readme(SWEEP), "\n## Method\n", "\n## Method\n\nCorrected.\n")
        self.commit()
        orphan = self.git("rev-parse", "--short", "HEAD")
        self.edit(self.readme(SWEEP), f'"{self.accepted}"', f'"{orphan}"')
        self.git("add", "-A")
        self.assertEqual(self.build()[1], [])
        self.git("commit", "-q", "--amend", "-m", "rebased")
        self.assertTrue(any("isn't in this branch's history" in e for e in self.build()[1]))

    def test_accepted_result_can_be_retracted(self):
        exp = "E-2026-11-16-transfer"
        self.edit(self.readme(exp), "status: done", "status: retracted")
        self.edit(self.root / "threads" / "transfer.md", "status: current", "status: retracted\n    retracted: The labels were wrong.")
        states, errors, _ = self.build()
        self.assertEqual(errors, [])
        self.assertEqual(states[exp], "text")

    def test_history_can_name_an_abandoned_experiment(self):
        self.edit(self.readme("E-2026-11-17-qwen-agg"), "status: running", "status: abandoned")
        thread = self.root / "threads" / "readout.md"
        self.edit(thread, "state: running", "state: open")
        self.edit(thread, "\nhistory:\n", '\nhistory:\n  - { experiment: E-2026-11-17-qwen-agg, date: 2026-11-18, line: "Dropped. It cost too much." }\n')
        self.assertEqual(self.build()[1], [])

    def test_unfinished_experiment_cant_be_reviewed(self):
        self.edit(self.readme("E-2026-11-17-qwen-agg"), "\n---\n", f'\nreviewed: {{ date: 2026-11-19, commit: "{self.accepted}" }}\n---\n')
        self.assertTrue(any("no result to accept" in e for e in self.build()[1]))

    def test_shallow_clone_can_still_compare(self):
        self.commit()
        clone = self.root.parent / "clone"
        subprocess.run(["git", "clone", "-q", "--depth", "1", self.root.as_uri(), str(clone)], check=True)
        self.root = clone.resolve()
        states, errors, _ = self.build()
        self.assertEqual(errors, [])
        self.assertEqual(states[SWEEP], "reviewed")


if __name__ == "__main__":
    unittest.main()
