"""light_checks.py on invented scopes: each check just below and at the point where it asks for an audit."""
import json
import unittest

from test_check_values import filler, tuned
from test_sandbox import Sandbox, day, entry, intake

PROV = "status: provisional"
HEAD = "---\nname: alpha\ndescription: %s\n---\n"


def provisional(n):
    return [entry(day(1), "gap", "provisional %d" % i, "claim %d" % i, PROV) for i in range(n)]


class Base(unittest.TestCase):
    def setUp(self):
        self.sb = Sandbox(self)

    def alpha(self, body="Body text.\n", notes=None, loads=1, raw=None):
        d = self.sb.skill("alpha", body=body, notes=notes)
        if raw is not None:
            self.sb.write(d / "SKILL.md", raw)
        if loads:        # an invented session transcript in which the skill was loaded
            line = json.dumps({"type": "assistant", "message": {"content": [
                {"type": "tool_use", "name": "Skill", "input": {"skill": "alpha"}}]}})
            self.sb.write(self.sb.claude / "projects" / "some-project" / "session.jsonl", (line + "\n") * loads)
        return d

    def check(self, *args, code=0):
        r = self.sb.run("light_checks.py", *args)
        self.assertEqual(r.returncode, code, r.stdout + r.stderr)
        lines = r.stdout.splitlines()
        return lines, (lines[-1] if lines else "")

    def skill(self):
        return self.check("--scope", "skill:alpha")


class SkillScope(Base):
    def test_clean_skill_recommends_light(self):
        d = self.alpha()
        lines, rec = self.skill()
        self.assertTrue(lines[0].startswith("light_checks skill:alpha (%s), " % d.resolve().as_posix()))
        self.assertEqual(lines[1:], [
            "  intake: 0 actionable, 0 provisional, 0 open",
            "  size: SKILL.md 8 lines, ~18 tok (ok)",
            "  values: ok",
            "  dead paths: ok",
            "  unverified: ok (none older than 30 days)",
            "  reach: 1 Skill loads or SKILL.md reads in 30 days",
            "recommend: light"])

    def test_actionable_at_fifteen_is_light_and_at_sixteen_heavy(self):
        self.alpha(notes=intake(*provisional(15)))
        lines, rec = self.skill()
        self.assertEqual(lines[1], "  intake: 15 actionable, 15 provisional, 15 open")
        self.assertEqual(rec, "recommend: light")
        self.alpha(notes=intake(*provisional(16)))
        lines, rec = self.skill()
        self.assertEqual(lines[1], "  intake: 16 actionable, 16 provisional, 16 open  [needs an audit]")
        self.assertEqual(rec, "recommend: heavy (major pass (16 actionable > 15))")

    def test_a_note_kept_twice_gets_a_drop_line(self):
        self.alpha(notes=intake(entry(day(9), "gap", "kept", "claim", "kept: %s" % day(8), "kept: %s" % day(2))))
        lines, rec = self.skill()
        self.assertIn("  intake: 1 notes kept twice with seen 1 (drop them this pass)", lines)
        self.assertEqual(rec, "recommend: light")

    def old_notes(self, n, kind):
        self.sb.set_constant("intake_list.py", 'NEW_SHAPE_FROM = ""', 'NEW_SHAPE_FROM = "%s"' % day(10))
        self.alpha(notes=intake(*[entry(day(20), kind, "old note %d" % i) for i in range(n)]))
        return self.skill()

    def test_old_shape_backlog_of_fifteen_is_light(self):
        lines, rec = self.old_notes(15, "gap")
        self.assertIn("  intake: old-shape backlog: 15 open (0 tool facts); a light pass skips them, an every-pass clears them", lines)
        self.assertEqual(lines[1], "  intake: 0 actionable, 0 provisional, 15 open")
        self.assertEqual(rec, "recommend: light")

    def test_old_shape_backlog_of_sixteen_is_heavy(self):
        lines, rec = self.old_notes(16, "gap")
        self.assertEqual(rec, "recommend: heavy (every-pass (old-shape backlog 16, 0 tool facts))")

    def test_four_old_tool_facts_are_light_and_five_heavy(self):
        lines, rec = self.old_notes(4, "fact")
        self.assertEqual(rec, "recommend: light")
        self.alpha(notes=intake(*[entry(day(20), "trap", "old trap %d" % i) for i in range(5)]))
        lines, rec = self.skill()
        self.assertEqual(rec, "recommend: heavy (every-pass (old-shape backlog 5, 5 tool facts))")

    def pointers(self, n):
        self.alpha(body="".join("Read `references/gone-%d.md`.\n\n" % i for i in range(n)))
        return self.skill()

    def test_dead_pointers_two_are_a_line_and_three_an_audit(self):
        lines, rec = self.pointers(2)
        self.assertIn("  values: 2 dead pointers", lines)
        self.assertEqual(rec, "recommend: light")
        lines, rec = self.pointers(3)
        self.assertIn("  values: 3 dead pointers  [needs an audit]", lines)
        self.assertEqual(rec, "recommend: heavy (rot sweep (3 dead pointers))")

    def duplicates(self, n):
        d = self.alpha()
        pairs = "".join(tuned(i) for i in range(1, n + 1))
        self.sb.write(d / "references" / "a.md", "# A\n\n" + filler(100) + pairs)
        self.sb.write(d / "references" / "b.md", "# B\n\n" + filler(200) + pairs)
        return self.skill()

    def test_value_duplicates_two_are_a_line_and_three_an_audit(self):
        lines, rec = self.duplicates(2)
        self.assertIn("  values: 2 value duplicates", lines)
        self.assertEqual(rec, "recommend: light")
        lines, rec = self.duplicates(3)
        self.assertEqual(rec, "recommend: heavy (rot sweep (3 value duplicates))")

    def test_a_usage_error_in_check_values_is_not_a_pass(self):
        self.alpha()
        self.sb.set_constant("check_values.py", '    print("control scan: %d files, %d finding(s)" % (len(targets), len(control)))',
                             '    die("simulated usage error")')
        lines, rec = self.skill()
        self.assertTrue(any(l.startswith("  values: not run (") for l in lines), lines)
        self.assertNotIn("  values: ok", lines)

    def test_a_control_byte_is_a_line(self):
        d = self.alpha()
        self.sb.write(d / "references" / "a.md", b"# A\n\na bell \x07 here\n")
        lines, rec = self.skill()
        self.assertIn("  values: 1 control bytes", lines)

    def dead(self, n):
        self.alpha(body="".join("See `~/.claude/gone-%d.md`.\n" % i for i in range(n))
                   + "Fine: `~/.claude/skills/alpha/SKILL.md`, `~/elsewhere/x.md`, `~/.claude/<name>/y.md`.\n")
        return self.skill()

    def test_dead_paths_two_are_a_line_and_three_an_audit(self):
        lines, rec = self.dead(2)
        self.assertIn("  dead paths: 2 (first: SKILL.md: ~/.claude/gone-0.md)", lines)
        self.assertEqual(rec, "recommend: light")
        lines, rec = self.dead(3)
        self.assertEqual(rec, "recommend: heavy (rot sweep (3 dead paths))")

    def markers(self, n, age):
        self.alpha(body="".join("UNVERIFIED(%s) claim %d.\n" % (day(age), i) for i in range(n)))
        return self.skill()

    def test_unverified_markers_count_only_past_thirty_days(self):
        lines, rec = self.markers(3, 30)
        self.assertIn("  unverified: ok (none older than 30 days)", lines)
        lines, rec = self.markers(2, 31)
        self.assertIn("  unverified: 2 UNVERIFIED markers older than 30 days", lines)
        self.assertEqual(rec, "recommend: light")
        lines, rec = self.markers(3, 31)
        self.assertEqual(rec, "recommend: heavy (rot sweep (3 old UNVERIFIED))")

    def described(self, n):
        self.alpha(raw=HEAD % ("d" * n) + "\nbody\n")
        lines, rec = self.skill()
        return lines[2], rec

    def test_description_length(self):
        size, rec = self.described(949)
        self.assertNotIn("description", size)
        size, rec = self.described(950)
        self.assertTrue(size.startswith("  size: description 950/1,024 chars; SKILL.md "))
        self.assertEqual(rec, "recommend: light")
        size, rec = self.described(1024)
        self.assertEqual(rec, "recommend: light")
        size, rec = self.described(1025)
        self.assertEqual(rec, "recommend: heavy (context audit (description 1,025 chars))")

    def test_entry_file_lines(self):
        head = HEAD % "short"
        self.alpha(raw=head + "line\n" * (500 - 4))
        lines, rec = self.skill()
        self.assertTrue(lines[2].startswith("  size: SKILL.md 500 lines, "))
        self.assertEqual(rec, "recommend: light")
        self.alpha(raw=head + "line\n" * (501 - 4))
        lines, rec = self.skill()
        self.assertEqual(rec, "recommend: heavy (context audit (SKILL.md over 500 lines or 5,000 tok))")

    def test_entry_file_tokens(self):
        head = HEAD % "short"
        self.alpha(raw=head + "y" * (20000 - len(head)))
        lines, rec = self.skill()
        self.assertEqual(lines[2], "  size: SKILL.md 5 lines, ~5,000 tok (ok)")
        self.alpha(raw=head + "y" * (20004 - len(head)))
        lines, rec = self.skill()
        self.assertEqual(rec, "recommend: heavy (context audit (SKILL.md over 500 lines or 5,000 tok))")

    def test_a_skill_nobody_loaded_needs_a_quality_review(self):
        self.alpha(loads=0)
        lines, rec = self.skill()
        self.assertIn("  reach: 0 Skill loads or SKILL.md reads in 30 days (preloads not counted)  [needs an audit]", lines)
        self.assertEqual(rec, "recommend: heavy (quality review (Reach axis: 0 loads))")


class ProjectScope(Base):
    def demo(self, claude_md=b"rules\n", base=None, notes=None):
        demo = self.sb.tmp / "demo"
        self.sb.write(demo / "CLAUDE.md", claude_md)
        if notes:
            self.sb.write(demo / ".claude" / "INTAKE.md", notes)
        if base:
            self.sb.write(self.sb.claude / "lessons-data" / "baselines" / "registry.json", json.dumps({"scopes": {"project:demo": {
                "path": str(demo), "date": day(9), "files": {"CLAUDE.md": {"chars": base}}}}}))
        return demo

    def test_clean_project_recommends_light(self):
        demo = self.demo()
        lines, rec = self.check("--scope", "project:demo", "--path", demo)
        self.assertEqual(lines[1:], [
            "  intake: 0 actionable, 0 provisional, 0 open",
            "  size: CLAUDE.md 6 chars, no baseline, 1 lines",
            "  values: ok",
            "  dead paths: ok",
            "  unverified: ok (none older than 30 days)",
            "recommend: light"])

    def test_instruction_file_lines(self):
        demo = self.demo(b"line\n" * 200)
        self.assertEqual(self.check("--scope", "project:demo", "--path", demo)[1], "recommend: light")
        demo = self.demo(b"line\n" * 201)
        self.assertEqual(self.check("--scope", "project:demo", "--path", demo)[1],
                         "recommend: heavy (context audit (CLAUDE.md 201 lines > 200))")

    def test_growth_over_the_baseline_found_through_the_registry(self):
        self.demo(b"x" * 1499, base=1000)
        lines, rec = self.check("--scope", "project:demo")
        self.assertEqual(lines[2], "  size: CLAUDE.md 1499 chars, baseline 1000 (%s), +50%%, 1 lines" % day(9))
        self.assertEqual(rec, "recommend: light")
        self.demo(b"x" * 1500, base=1000)
        self.assertEqual(self.check("--scope", "project:demo")[1], "recommend: heavy (project audit (CLAUDE.md +50%))")

    def test_project_notes_and_text_checks(self):
        demo = self.demo(("See `~/.claude/gone-%d.md`.\n" * 3 % (0, 1, 2)).encode(), notes=intake(*provisional(16)))
        lines, rec = self.check("--scope", "project:demo", "--path", demo)
        self.assertEqual(lines[1], "  intake: 16 actionable, 16 provisional, 16 open  [needs an audit]")
        self.assertEqual(rec, "recommend: heavy (major pass (16 actionable > 15); project audit (3 dead paths))")


class GlobalScope(Base):
    def setup_global(self, chars=1000, base=None, notes=None):
        self.sb.write(self.sb.claude / "CLAUDE.md", b"x" * chars)
        if notes:
            self.sb.write(self.sb.claude / "INTAKE.md", notes)
        if base:
            self.sb.write(self.sb.claude / "lessons-data" / "baselines" / "registry.json", json.dumps({"scopes": {"global": {
                "date": day(9), "files": {"CLAUDE.md": {"chars": base}}}}}))

    def test_clean_global_recommends_light(self):
        self.setup_global()
        lines, rec = self.check("--scope", "global")
        self.assertEqual(lines[1:], [
            "  intake: 0 actionable, 0 provisional, 0 open",
            "  values: ok",
            "  dead paths: ok",
            "  unverified: ok (none older than 30 days)",
            "  always-loaded: 1,000 chars, no baseline",
            "recommend: light"])

    def test_always_loaded_growth(self):
        self.setup_global(1099, base=1000)
        lines, rec = self.check("--scope", "global")
        self.assertIn("  always-loaded: 1,099 chars, baseline 1,000 (%s), +10%%" % day(9), lines)
        self.assertEqual(rec, "recommend: light")
        self.setup_global(1100, base=1000)
        self.assertEqual(self.check("--scope", "global")[1], "recommend: heavy (context audit (always-loaded +10%))")

    def test_memory_index_limits(self):
        self.setup_global()
        index = self.sb.tmp / "MEMORY.md"
        for text, over in ((b"line\n" * 200, False), (b"line\n" * 201, True),
                           (b"y" * 24999 + b"\n", False), (b"y" * 25000 + b"\n", True)):
            self.sb.write(index, text)
            lines, rec = self.check("--scope", "global", "--memory-index", index)
            line = [l for l in lines if l.startswith("  memory index: ")][0]
            self.assertEqual("(past the load limit)" in line, over, line)
            self.assertEqual(rec, "recommend: heavy (context audit (MEMORY.md index past its load limit))" if over
                             else "recommend: light")

    def test_global_notes_count(self):
        self.setup_global(notes=intake(*provisional(16), name="GLOBAL"))
        self.assertEqual(self.check("--scope", "global")[1], "recommend: heavy (major pass (16 actionable > 15))")

    def test_missing_instruction_file_is_named_not_passed(self):
        self.sb.skill("alpha")                     # the harness folder exists, the instruction file does not
        lines, rec = self.check("--scope", "global")
        self.assertIn("  values: no files", lines)
        self.assertIn("  always-loaded: 0 chars, no baseline", lines)


class StateFile(Base):
    def test_result_is_written_into_an_existing_due_row_only(self):
        self.alpha(notes=intake(*provisional(5)))
        self.check("--scope", "skill:alpha")
        self.assertFalse(self.sb.due.exists())                       # no row, so nothing is created
        self.sb.run("intake_list.py", "--counts")
        before = self.sb.due.read_text(encoding="utf-8")
        self.check("--scope", "skill:alpha", "--no-write")
        self.assertEqual(self.sb.due.read_text(encoding="utf-8"), before)
        self.check("--scope", "skill:alpha")
        row = self.sb.due_rows()["skill:alpha"]
        self.assertEqual(row["recommend"], "light")
        self.assertEqual(sorted(row["light_checks"]), ["actionable", "dead paths", "reach", "run", "size", "unverified", "values"])
        self.assertEqual(row["light_checks"]["actionable"], "intake: 5 actionable, 5 provisional, 5 open")
        # the next intake run keeps both while the scope stays due
        self.sb.run("intake_list.py", "--counts")
        self.assertEqual(self.sb.due_rows()["skill:alpha"]["recommend"], "light")


class ScopeErrors(Base):
    def test_unknown_skill_names_the_nearest(self):
        self.alpha()
        lines, rec = self.check("--scope", "skill:alhpa", code=2)
        self.assertEqual(lines, ["light_checks skill:alhpa: no such skill; did you mean skill:alpha? (or pass --path DIR)"])

    def test_bare_library_name_resolves_to_its_label(self):
        lib = self.sb.tmp / "library"
        self.sb.write(lib / ".claude-plugin" / "marketplace.json",
                      json.dumps({"plugins": [{"name": "my-bundle", "source": "./plugins/my-bundle"}]}))
        self.sb.write(lib / "plugins" / "my-bundle" / "skills" / "style-guide" / "SKILL.md", HEAD % "short")
        self.sb.write(self.sb.claude / "plugins" / "known_marketplaces.json",
                      json.dumps({"local": {"source": {"source": "directory", "path": str(lib)}}}))
        lines, rec = self.check("--scope", "skill:style-guide")
        self.assertTrue(lines[0].startswith("light_checks skill:style-guide -> skill:my-bundle:style-guide ("))

    def test_scope_of_no_known_kind(self):
        for scope in ("everything", "skill:", "project:"):
            lines, rec = self.check("--scope", scope, "--path", self.sb.work, code=2)
            self.assertEqual(lines, ["light_checks %s: scope must be global, skill:<label> or project:<folder>" % scope])

    def test_project_that_cannot_be_found(self):
        lines, rec = self.check("--scope", "project:nowhere", code=2)
        self.assertEqual(lines, ["light_checks project:nowhere: folder not found; pass --path DIR"])

    def test_global_without_a_harness_folder_creates_nothing(self):
        sb = Sandbox(self, install=False)
        r = sb.run("light_checks.py", "--scope", "global")
        self.assertEqual(r.returncode, 2)
        self.assertEqual(r.stdout.strip(), "light_checks global: folder not found; pass --path DIR")
        self.assertEqual(sb.tree(sb.home), [])


if __name__ == "__main__":
    unittest.main()
