"""intake_list.py run on invented notes: entry parsing, every due signal, the state file."""
import json
import re
import unittest

from test_sandbox import Sandbox, day, entry, intake

PROV = "status: provisional"


def provisional(n, start=0):
    return [entry(day(1), "gap", "provisional %d" % i, "claim %d" % i, PROV) for i in range(start, start + n)]


class Parsing(unittest.TestCase):
    def setUp(self):
        self.sb = Sandbox(self)
        d = day(3)
        self.d = d
        self.sb.skill("alpha", notes=intake(
            entry(d, "gap", "plain"),
            entry(d, "trap", "held one", "claim", "**Held %s:** waiting on a re-run" % d),
            entry(d, "gap", "still", "claim", "**Still held:** same reason"),
            entry(d, "gap", "held up", "claim", "**Held up** by something else"),
            entry(d, "gap", "memos", "claim", "**The held memos** stay", "```", "## %s | fact | inside a fence" % d, "```"),
            "## Merge log\n\n### Pass of %s\n- %s cleared 3\n\n" % (d, d)))

    def test_counts_dated_headings_and_the_held_marker(self):
        r = self.sb.run("intake_list.py", "--counts")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout.splitlines(), [
            "alpha: 3 open, 2 held",
            "no intake file: lessons-pass, GLOBAL",
            "total: 3 open, 2 held",
            "due: none"])

    def test_full_list_has_one_row_per_entry_with_its_state(self):
        out = self.sb.run("intake_list.py").stdout
        self.assertIn("## alpha: 3 open, 2 held\n", out)
        rows = [l for l in out.splitlines() if re.match(r"\s+\d+\. ", l)]
        self.assertEqual(len(rows), 5)
        self.assertRegex(rows[0], r"^  1\. %s  open  gap " % self.d)
        self.assertRegex(rows[1], r"^  2\. %s  held  trap " % self.d)
        self.assertRegex(rows[2], r"  held  gap ")
        self.assertRegex(rows[3], r"  open  gap ")
        self.assertRegex(rows[4], r"  open  gap ")

    def test_open_only_leaves_held_rows_out(self):
        out = self.sb.run("intake_list.py", "--open-only").stdout
        rows = [l for l in out.splitlines() if re.match(r"\s+\d+\. ", l)]
        self.assertEqual(len(rows), 3)
        self.assertNotIn("  held  ", out)

    def test_other_forms_are_read_and_warned_about(self):
        d = self.d
        self.sb.skill("beta", notes="# Intake - beta\n\n- %s a loose dated bullet\n\n" % d
                      + "### A title (demo, %s)\nbody text\n\n" % d
                      + "- status: provisional | from: a worker | bullet claim\n\n"
                      + "## Merge log\n\n- %s cleared\n\n" % d
                      + entry(d, "gap", "late"))
        out = self.sb.run("intake_list.py").stdout
        self.assertIn("## beta: 3 open, 1 provisional, 1 actionable\n", out)
        self.assertRegex(out, re.compile(r"  open  ###-format   A title \(demo, %s\) body text$" % d, re.M))
        self.assertRegex(out, r"  prov  bullet       bullet claim")
        self.assertIn("WARNING beta: 1 entries below ## Merge log (step 4 moves them above)", out)
        self.assertIn("WARNING beta: 1 bullet-form entries (read; a pass rewrites them as ## headings)", out)
        self.assertIn("WARNING beta: 1 dated bullets outside entries (rewrite as ## <date> | ... headings)", out)
        counts = self.sb.run("intake_list.py", "--counts").stdout
        self.assertIn("beta: 3 open\n", counts)
        self.assertNotIn("WARNING", counts)


class Signals(unittest.TestCase):
    def setUp(self):
        self.sb = Sandbox(self)

    def due(self, *args, cwd=None):
        out = self.sb.run("intake_list.py", "--counts", *args, cwd=cwd).stdout
        return [l for l in out.splitlines() if l.startswith("due: ")][-1]

    def four_actionable(self):
        d = day(2)
        return [entry(d, "gap", "first provisional", "claim", PROV),
                entry(d, "gap", "second provisional", "claim", PROV),
                entry(d, "fact", "a tool fact", "claim waiting on a re-run"),
                entry(d, "gap", "repeat me", "claim seen once"),
                entry(day(1), "gap", "seen again", "claim",
                      "recurrence_of: %s | gap | proposed home: SKILL.md repeat me" % d),
                entry(d, "fact", "a checked fact", "claim", "checked_at: %s" % d),
                entry(d, "trap", "a held trap", "claim", "**Held %s:** parked" % d),
                entry(d, "gap", "a stale one", "claim", "status: stale", "seen: 3")]

    def test_skill_below_five_actionable_is_not_due(self):
        self.sb.skill("alpha", notes=intake(*self.four_actionable()))
        self.assertEqual(self.due(), "due: none")
        self.assertIn("## alpha: 7 open, 1 held, 2 provisional, 4 actionable\n", self.sb.run("intake_list.py").stdout)

    def test_skill_at_five_actionable_is_due(self):
        self.sb.skill("alpha", notes=intake(*self.four_actionable(), entry(day(1), "measurement", "one more", "claim")))
        self.assertEqual(self.due(), "due: skill:alpha (5 actionable (>= 5))")
        row = self.sb.due_rows()["skill:alpha"]
        self.assertEqual((row["size"], row["actionable"], row["provisional"]), ("triggered", 5, 2))
        self.assertEqual(row["path"], (self.sb.skills / "alpha").resolve().as_posix())

    def test_an_explicit_seen_count_makes_a_note_actionable(self):
        self.sb.skill("alpha", notes=intake(entry(day(1), "gap", "counted", "claim", "seen: 2")))
        self.assertIn("## alpha: 1 open, 1 actionable\n", self.sb.run("intake_list.py").stdout)

    def test_size_turns_major_above_fifteen_actionable(self):
        self.sb.skill("alpha", notes=intake(*provisional(15)))
        self.due()
        self.assertEqual(self.sb.due_rows()["skill:alpha"]["size"], "triggered")
        self.sb.skill("alpha", notes=intake(*provisional(16)))
        self.due()
        self.assertEqual(self.sb.due_rows()["skill:alpha"]["size"], "major")

    def project(self, n_own, n_in_skill=0):
        demo = self.sb.tmp / "demo"
        self.sb.write(demo / ".claude" / "INTAKE.md", intake(*provisional(n_own), name="demo"))
        if n_in_skill:
            self.sb.write(demo / ".claude" / "skills" / "tool" / "INTAKE.md", intake(*provisional(n_in_skill, 50)))
        return demo

    def test_project_below_five_provisional_is_not_due(self):
        demo = self.project(3, 1)
        out = self.sb.run("intake_list.py", "--counts", "--project", demo).stdout
        self.assertEqual(out.splitlines(), [
            "demo/tool: 1 open",
            "no intake file: lessons-pass, GLOBAL",
            "total: 1 open, 0 held",
            "project:demo: 3 open",
            "outside total: 3 open, 0 held (1 project intakes)",
            "project:demo: no CLAUDE.md",
            "due: none"])

    def test_project_at_five_provisional_is_due(self):
        demo = self.project(4, 1)
        self.assertEqual(self.due("--project", demo), "due: project:demo (5 provisional (>= 5))")
        row = self.sb.due_rows()["project:demo"]
        self.assertEqual((row["size"], row["provisional"], row["path"]), ("triggered", 5, demo.resolve().as_posix()))

    def registered(self, chars, base=1000):
        demo = self.sb.tmp / "demo"
        self.sb.write(demo / "CLAUDE.md", b"x" * chars)
        self.sb.write(self.sb.claude / "lessons-data" / "baselines" / "registry.json", json.dumps({"scopes": {"project:demo": {
            "path": str(demo), "date": day(9), "files": {"CLAUDE.md": {"chars": base}}}}}))

    def test_project_growth_just_below_a_fifth_is_not_due(self):
        self.registered(1199)
        out = self.sb.run("intake_list.py", "--counts").stdout
        self.assertIn("project:demo: CLAUDE.md 1199 chars, baseline 1000 (%s), +20%%\n" % day(9), out)
        self.assertTrue(out.endswith("due: none\n"))

    def test_project_growth_at_a_fifth_is_due(self):
        self.registered(1200)
        self.assertEqual(self.due(), "due: project:demo (CLAUDE.md +20%% over baseline %s)" % day(9))

    def test_project_without_a_baseline_never_fires_on_growth(self):
        demo = self.sb.tmp / "demo"
        self.sb.write(demo / "CLAUDE.md", b"x" * 5000)
        out = self.sb.run("intake_list.py", "--counts", "--project", demo).stdout
        self.assertIn("project:demo: CLAUDE.md 5000 chars, no baseline\n", out)
        self.assertTrue(out.endswith("due: none\n"))

    def test_the_working_folder_counts_as_a_project_when_it_has_an_instruction_file(self):
        self.sb.write(self.sb.work / "CLAUDE.md", "rules\n")
        self.assertIn("project:work: CLAUDE.md 6 chars, no baseline\n", self.sb.run("intake_list.py", "--counts").stdout)

    def test_global_without_a_provisional_note_is_not_due(self):
        self.sb.write(self.sb.claude / "INTAKE.md", intake(entry(day(1), "fact", "a global fact"), name="GLOBAL"))
        out = self.sb.run("intake_list.py", "--counts").stdout
        self.assertIn("GLOBAL: 1 open\n", out)
        self.assertTrue(out.endswith("due: none\n"))

    def test_global_with_one_provisional_note_is_due(self):
        self.sb.write(self.sb.claude / "INTAKE.md", intake(*provisional(1), name="GLOBAL"))
        self.assertEqual(self.due(), "due: global (1 provisional in GLOBAL)")
        self.assertEqual(self.sb.due_rows()["global"]["path"], self.sb.claude.resolve().as_posix())

    def test_a_provisional_note_scoped_global_elsewhere_fires_global(self):
        self.sb.skill("alpha", notes=intake(entry(day(1), "gap", "wide", "claim", PROV, "scope: global")))
        self.assertEqual(self.due(), "due: global (1 provisional with scope: global outside GLOBAL)")
        self.sb.skill("alpha", notes=intake(entry(day(1), "gap", "narrow", "claim", PROV, "scope: skill")))
        self.assertEqual(self.due(), "due: none")

    def gaps(self, n):
        return intake(*[entry(day(1), "gap", "note %d" % i) for i in range(n)])

    def test_major_flag_just_below_forty_open(self):
        self.sb.skill("alpha", notes=self.gaps(39))
        self.assertIn("total: 39 open, 0 held\n", self.sb.run("intake_list.py", "--counts").stdout)

    def test_major_flag_at_forty_open(self):
        self.sb.skill("alpha", notes=self.gaps(40))
        self.assertIn("total: 40 open, 0 held. At or past 40 open: alpha\n", self.sb.run("intake_list.py", "--counts").stdout)
        self.assertIn("total: 40 open, 0 held\n", self.sb.run("intake_list.py", "--counts", "--trigger", "41").stdout)


class OldShape(unittest.TestCase):
    def test_notes_before_the_cut_over_date_are_never_actionable(self):
        sb = Sandbox(self)
        sb.set_constant("intake_list.py", 'NEW_SHAPE_FROM = ""', 'NEW_SHAPE_FROM = "%s"' % day(10))
        old = day(20)
        sb.skill("alpha", notes=intake(
            entry(old, "fact", "old fact"),
            entry(old, "gap", "old but provisional", "claim", PROV),
            entry(old, "fact", "old and kept", "claim", "kept: %s" % day(12)),
            entry(day(5), "fact", "new fact")))
        self.assertIn("## alpha: 4 open, 1 provisional, 2 actionable\n", sb.run("intake_list.py").stdout)

    def test_without_a_cut_over_date_every_dated_note_is_new_shape(self):
        sb = Sandbox(self)
        sb.skill("alpha", notes=intake(entry(day(900), "fact", "an early fact")))
        self.assertIn("## alpha: 1 open, 1 actionable\n", sb.run("intake_list.py").stdout)


class StateFile(unittest.TestCase):
    def setUp(self):
        self.sb = Sandbox(self)
        self.sb.skill("alpha", notes=intake(*provisional(5)))

    def test_shape_of_the_state_file(self):
        self.sb.run("intake_list.py", "--counts")
        doc = self.sb.due_doc()
        self.assertEqual(sorted(doc), ["due", "generated", "thresholds"])
        self.assertEqual(doc["thresholds"], {"provisional": 5, "growth": 0.2, "actionable": 5, "max_triggered_rows": 15})
        self.assertRegex(doc["generated"], r"^[0-9-]{10}T[0-9:]{8}Z$")
        (row,) = doc["due"]
        self.assertEqual(sorted(row), ["actionable", "path", "provisional", "reasons", "scope", "since", "size"])
        self.assertEqual(row["reasons"], ["5 actionable (>= 5)"])
        self.assertEqual(row["since"], day(0))
        self.assertEqual(self.sb.tree(self.sb.claude / "lessons-data"), ["pass-due.json"])   # no temp file left

    def test_since_extra_keys_and_unscanned_rows_carry_over(self):
        self.sb.run("intake_list.py", "--counts")
        doc = self.sb.due_doc()
        doc["due"][0].update(since="earlier", recommend="light", light_checks={"size": "size: ok"})
        doc["due"].append({"scope": "project:elsewhere", "reasons": ["kept from another run"], "since": "long ago"})
        self.sb.write(self.sb.due, json.dumps(doc))
        out = self.sb.run("intake_list.py", "--counts").stdout
        self.assertIn("due: skill:alpha (5 actionable (>= 5)); project:elsewhere (kept from another run)\n", out)
        rows = self.sb.due_rows()
        self.assertEqual((rows["skill:alpha"]["since"], rows["skill:alpha"]["recommend"]), ("earlier", "light"))
        self.assertEqual(rows["skill:alpha"]["light_checks"], {"size": "size: ok"})
        self.assertEqual(rows["project:elsewhere"]["since"], "long ago")
        # a scanned scope that is no longer due leaves the file; the unscanned one stays
        self.sb.skill("alpha", notes=intake(*provisional(4)))
        self.sb.run("intake_list.py", "--counts")
        self.assertEqual(list(self.sb.due_rows()), ["project:elsewhere"])

    def test_due_file_argument_moves_the_write(self):
        other = self.sb.tmp / "elsewhere" / "due.json"
        self.sb.run("intake_list.py", "--counts", "--due-file", other)
        self.assertIn("skill:alpha", self.sb.due_rows(other))
        self.assertFalse(self.sb.due.exists())

    def test_a_state_file_that_cannot_be_written_is_one_warning_line(self):
        blocker = self.sb.write(self.sb.tmp / "blocker", "a file where a folder is needed")
        r = self.sb.run("intake_list.py", "--counts", "--due-file", blocker / "due.json")
        self.assertEqual(r.returncode, 0)
        self.assertIn("WARNING due.json not written: ", r.stdout)
        self.assertIn("due: skill:alpha", r.stdout)

    def test_a_damaged_state_file_or_registry_is_ignored(self):
        for due, registry in (("not json", "not json"), ('{"due": 7}', '{"scopes": []}'),
                              ('[1, 2]', '{"scopes": {"project:demo": "oops", "global": 3}}')):
            self.sb.write(self.sb.due, due)
            self.sb.write(self.sb.claude / "lessons-data" / "baselines" / "registry.json", registry)
            demo = self.sb.write(self.sb.tmp / "demo" / "CLAUDE.md", "rules\n").parent
            r = self.sb.run("intake_list.py", "--counts", "--project", demo)
            self.assertEqual(r.returncode, 0)
            self.assertIn("project:demo: CLAUDE.md 6 chars, no baseline\n", r.stdout)
            self.assertIn("skill:alpha", self.sb.due_rows())


class EmptySetup(unittest.TestCase):
    def test_no_notes_no_state_folder_no_harness_folder(self):
        sb = Sandbox(self, install=False)
        self.assertFalse(sb.claude.exists())
        for args in (["--counts"], []):
            r = sb.run("intake_list.py", *args)
            self.assertEqual(r.returncode, 0)
            self.assertEqual(r.stderr, "")
            self.assertEqual(r.stdout.splitlines(), ["no intake file: lessons-pass, GLOBAL", "total: 0 open, 0 held", "due: none"])
        self.assertEqual(sb.tree(sb.home), [".claude/lessons-data/pass-due.json"])   # the one file it says it creates
        self.assertEqual(sb.due_doc()["due"], [])

    def test_missing_folders_given_as_arguments(self):
        sb = Sandbox(self, install=False)
        r = sb.run("intake_list.py", "--counts", "--root", sb.tmp / "nowhere", "--project", sb.tmp / "nothing")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stdout.splitlines(), ["no intake file: GLOBAL", "total: 0 open, 0 held", "due: none"])


if __name__ == "__main__":
    unittest.main()
