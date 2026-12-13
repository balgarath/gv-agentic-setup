"""check_values.py on an invented skill: one passing corpus, then one failing case per check."""
import unittest

from test_sandbox import Sandbox, word


def filler(start, n=6):
    """Paragraphs of words used nowhere else, so shared words in the real sentences stay rare."""
    return "".join("%s %s %s plain filler.\n\n" % (word(start + 3 * i), word(start + 3 * i + 1), word(start + 3 * i + 2))
                   for i in range(n))


def tuned(i, value=None):
    """A sentence giving a tuned value in a context of four words that pair `i` alone uses."""
    w = [word(400 + 10 * i + k) for k in range(4)]
    return "The %s %s %s %s setting is %s here.\n\n" % (w[0], w[1], w[2], w[3], value or "0.37%d" % i)


class Corpus(unittest.TestCase):
    def setUp(self):
        self.sb = Sandbox(self)

    def build(self, a="", b="", skill_md="", name="gamma"):
        d = self.sb.skill(name, body="Entry text.\n\n" + skill_md)
        self.sb.write(d / "references" / "a.md", "# A\n\n" + filler(100) + a)
        self.sb.write(d / "references" / "b.md", "# B\n\n" + filler(200) + b)
        return d

    def run_on(self, d, *args):
        return self.sb.run("check_values.py", d, *args)


class Passing(Corpus):
    def test_clean_corpus_exits_zero(self):
        d = self.build(a=tuned(1), b=tuned(2), skill_md="See `references/a.md` for the numbers.\n")
        r = self.run_on(d)
        self.assertEqual(r.returncode, 0, r.stdout + r.stderr)
        lines = r.stdout.splitlines()
        self.assertEqual(lines[0], "check_values: 3 files, 2 tuned values, 0 cross-file duplicate(s), 0 allowed")
        self.assertIn("control scan: 3 files, 0 finding(s)", lines)
        self.assertIn("pointer scan: 3 files, 0 finding(s)", lines)
        self.assertEqual(lines[-1], "OK")

    def test_same_value_in_an_unrelated_context_is_not_a_finding(self):
        d = self.build(a=tuned(1), b=tuned(2, "0.371"))
        self.assertEqual(self.run_on(d).returncode, 0)

    def test_two_files_that_disagree_are_not_found(self):
        d = self.build(a=tuned(1, "0.371"), b=tuned(1, "0.372"))     # the limit the header states
        self.assertEqual(self.run_on(d).returncode, 0)

    def test_repeats_inside_one_file_are_advisory(self):
        d = self.build(a=tuned(1) + filler(300, 2) + tuned(1))
        r = self.run_on(d, "--within-file")
        self.assertEqual(r.returncode, 0)
        self.assertIn("advisory, repeats inside one file (1, not counted in the exit status):", r.stdout)
        self.assertRegex(r.stdout, r"0\.371 - references/a\.md:\d+ \| references/a\.md:\d+")


class ValueDuplicates(Corpus):
    def test_a_number_after_a_reference_word_is_not_a_tuned_value(self):
        for label in ("ticket", "chapter", "tier", "rank"):
            t = tuned(1, "%s 0.371" % label)
            d = self.build(a=t, b=t, name="gamma-" + label)
            self.assertEqual(self.run_on(d).returncode, 0, label)

    def test_same_value_same_context_in_two_files_fails(self):
        d = self.build(a=tuned(1), b=tuned(1))
        r = self.run_on(d, "--explain")
        self.assertEqual(r.returncode, 1)
        self.assertIn("1 cross-file duplicate(s), 0 allowed", r.stdout)
        self.assertRegex(r.stdout, r"0\.371 - references/a\.md:\d+ \| references/b\.md:\d+")
        self.assertIn("    context shared: ", r.stdout)
        self.assertIn("FAIL: fix by keeping one canonical home and deleting the other copy", r.stdout)
        self.assertNotIn("\nOK", r.stdout)

    def test_allowlist_beside_the_skill_suppresses_it(self):
        d = self.build(a=tuned(1), b=tuned(1))
        self.sb.write(d / "scripts" / "check_values.allow", "# exceptions\n0.371 | the same default, stated twice on purpose\n")
        r = self.run_on(d, "--list-allowed")
        self.assertEqual(r.returncode, 0)
        self.assertIn("0 cross-file duplicate(s), 1 allowed", r.stdout)
        self.assertIn("allowed by check_values.allow:", r.stdout)
        # --allow replaces discovery: with another, empty list the finding is back
        other = self.sb.write(self.sb.tmp / "other.allow", "# nothing\n")
        self.assertEqual(self.run_on(d, "--allow", other).returncode, 1)

    def test_allowlist_limited_to_other_files_does_not_cover_it(self):
        d = self.build(a=tuned(1), b=tuned(1))
        self.sb.write(d / "scripts" / "check_values.allow", "0.371 @ a.md,c.md | only those two\n")
        self.assertEqual(self.run_on(d).returncode, 1)

    def test_allowlist_entry_without_a_reason_is_an_error(self):
        d = self.build(a=tuned(1), b=tuned(1))
        self.sb.write(d / "scripts" / "check_values.allow", "0.371\n")
        r = self.run_on(d)
        self.assertEqual(r.returncode, 2)
        self.assertIn("allowlist entry has no reason (VALUE [@ files] | REASON)", r.stderr)

    def test_allowlist_entry_that_matches_nothing_is_noted(self):
        d = self.build(a=tuned(1))
        self.sb.write(d / "scripts" / "check_values.allow", "0.999 | long gone\n")
        r = self.run_on(d)
        self.assertEqual(r.returncode, 0)
        self.assertIn("note: check_values.allow line 1 (0.999) matched nothing; remove it if stale", r.stderr)


class ControlScan(Corpus):
    def fails_with(self, data, what):
        d = self.build()
        self.sb.write(d / "INTAKE.md", b"# Intake\n\nline two\n" + data + b"\n")    # intake files are scanned too
        r = self.run_on(d)
        self.assertEqual(r.returncode, 1, r.stdout)
        self.assertIn("control scan: 4 files, 1 finding(s)", r.stdout)
        self.assertRegex(r.stdout, r"INTAKE\.md:4 %s\n" % what)
        self.assertIn("FAIL: stray control bytes", r.stdout)

    def test_a_stray_control_byte_fails(self):
        self.fails_with(b"path with a bell \x07 in it", "0x07")

    def test_a_tab_after_line_start_fails(self):
        self.fails_with(b"path with a\ttab in it", "TAB after line start")

    def test_a_lone_carriage_return_fails(self):
        self.fails_with(b"a lone return \r in it", "0x0D")

    def test_leading_tab_and_windows_line_ends_pass(self):
        d = self.build()
        self.sb.write(d / "INTAKE.md", b"# Intake\r\n\r\n\tindented line\r\n")
        r = self.run_on(d)
        self.assertEqual(r.returncode, 0, r.stdout)
        self.assertIn("control scan: 4 files, 0 finding(s)", r.stdout)


class PointerScan(Corpus):
    def test_a_backticked_path_that_exists_nowhere_fails(self):
        d = self.build(skill_md="Read `references/missing.md` first.\n")
        r = self.run_on(d)
        self.assertEqual(r.returncode, 1)
        self.assertIn("pointer scan: 3 files, 1 finding(s)", r.stdout)
        self.assertRegex(r.stdout, r"SKILL\.md:\d+ references/missing\.md\n")
        self.assertIn("FAIL: a backticked skill path points at nothing.", r.stdout)

    def test_pointers_that_resolve_pass(self):
        self.build(name="delta")
        d = self.build(skill_md="Own `references/a.md`, sibling `delta/references/b.md`, home "
                                "`~/.claude/skills/gamma/references/b.md`.\n\n```\n`references/in-a-fence.md`\n```\n")
        r = self.run_on(d)
        self.assertEqual(r.returncode, 0, r.stdout)

    def test_a_dead_home_path_and_a_dead_namespaced_path_fail(self):
        d = self.build(skill_md="Home `~/.claude/skills/gamma/references/zzz.md`, library `nobody:thing/scripts/x.py`.\n")
        r = self.run_on(d)
        self.assertEqual(r.returncode, 1)
        self.assertIn("pointer scan: 3 files, 2 finding(s)", r.stdout)


class DefaultsAndUsage(Corpus):
    def test_as_shipped_no_path_is_a_usage_message(self):
        r = self.sb.run("check_values.py")
        self.assertEqual(r.returncode, 2)
        self.assertEqual(r.stderr.strip(),
                         "check_values: no markdown files to scan (give a PATH, or name your skills in DEFAULT_SKILLS)")

    def test_named_default_skill_is_scanned(self):
        self.build(a=tuned(1), b=tuned(1))
        self.sb.set_constant("check_values.py", "DEFAULT_SKILLS = ()", 'DEFAULT_SKILLS = ("gamma",)')
        r = self.sb.run("check_values.py")
        self.assertEqual(r.returncode, 1)
        self.assertIn("check_values: 3 files, 2 tuned values, 1 cross-file duplicate(s), 0 allowed", r.stdout)

    def test_missing_default_skill_is_loud(self):
        self.build()
        self.sb.set_constant("check_values.py", "DEFAULT_SKILLS = ()", 'DEFAULT_SKILLS = ("gamma", "ghost")')
        r = self.sb.run("check_values.py")
        self.assertEqual(r.returncode, 1)
        self.assertIn("WARNING: default skill 'ghost' not found", r.stderr)
        self.assertIn("FAIL: default skill(s) not found, so not scanned: ghost", r.stdout)

    def test_a_path_that_does_not_exist_is_a_message(self):
        r = self.sb.run("check_values.py", self.sb.tmp / "nowhere.md")
        self.assertEqual(r.returncode, 2)
        self.assertIn("check_values: no such file: ", r.stderr)

    def test_a_file_that_is_not_markdown_is_a_message(self):
        r = self.sb.run("check_values.py", self.sb.write(self.sb.tmp / "notes.txt", "x\n"))
        self.assertEqual(r.returncode, 2)
        self.assertIn("check_values: not a markdown file or directory: ", r.stderr)

    def test_a_folder_without_markdown_is_a_message(self):
        (self.sb.tmp / "bare").mkdir()
        r = self.sb.run("check_values.py", self.sb.tmp / "bare")
        self.assertEqual(r.returncode, 2)
        self.assertEqual(r.stderr.strip(), "check_values: no markdown files to scan")


if __name__ == "__main__":
    unittest.main()
