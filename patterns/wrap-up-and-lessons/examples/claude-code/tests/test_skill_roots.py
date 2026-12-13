"""skill_roots.py on an invented harness folder: personal skills, library skills, name lookup."""
import json
import unittest

from test_sandbox import Sandbox


class Discovery(unittest.TestCase):
    def setUp(self):
        self.sb = sb = Sandbox(self)
        sb.skill("alpha")
        sb.write(sb.skills / "no-entry-file" / "notes.md", "a folder without SKILL.md is not a skill\n")
        sb.write(sb.skills / ".hidden" / "SKILL.md", "hidden folders are skipped\n")
        # one library repo registered in the marketplace list, one in the settings file
        self.lib = lib = sb.tmp / "library"
        sb.write(lib / ".claude-plugin" / "marketplace.json",
                 json.dumps({"plugins": [{"name": "listed", "source": "./plugins/listed"}]}))
        sb.write(lib / "plugins" / "listed" / "skills" / "style-guide" / "SKILL.md", "x\n")
        sb.write(lib / ".claude-plugin" / "marketplace.json",
                 json.dumps({"plugins": [{"name": "listed", "source": "./plugins/listed"},
                                         {"name": "other", "source": "./plugins/my-plugin"}]}))
        sb.write(lib / "plugins" / "my-plugin" / ".claude-plugin" / "plugin.json", json.dumps({"name": "renamed"}))
        sb.write(lib / "plugins" / "my-plugin" / "skills" / "alpha" / "SKILL.md", "x\n")
        self.lib2 = lib2 = sb.tmp / "second-library"
        sb.write(lib2 / ".claude-plugin" / "marketplace.json",
                 json.dumps({"plugins": [{"name": "extra", "source": "./plugins/extra"}]}))
        sb.write(lib2 / "plugins" / "extra" / "skills" / "release-notes" / "SKILL.md", "x\n")
        sb.write(sb.claude / "plugins" / "known_marketplaces.json", json.dumps({
            "local": {"source": {"source": "directory", "path": str(lib)}},
            "remote": {"source": {"source": "github", "repo": "someone/something"}},
            "gone": {"source": {"source": "directory", "path": str(sb.tmp / "not-there")}}}))
        sb.write(sb.claude / "settings.json", json.dumps({"extraKnownMarketplaces": {
            "second": {"source": {"source": "directory", "path": str(lib2)}},
            "again": {"source": {"source": "directory", "path": str(lib)}}}}))
        # a pinned snapshot that must never be read
        sb.write(sb.claude / "plugins" / "cache" / "local" / "listed" / "skills" / "stale-copy" / "SKILL.md", "x\n")

    def table(self):
        r = self.sb.run("skill_roots.py")
        self.assertEqual(r.returncode, 0)
        return r.stdout.splitlines()

    def test_table_lists_personal_then_library_skills(self):
        lines = self.table()
        repos = [l for l in lines if l.startswith("library repo: ")]
        self.assertEqual(repos, ["library repo: %s" % self.lib, "library repo: %s" % self.lib2])
        labels = [l.split()[0] for l in lines if not l.startswith("library repo: ")]
        self.assertEqual(labels, ["alpha", "listed:style-guide", "renamed:alpha", "extra:release-notes"])

    def test_cache_and_non_skills_are_left_out(self):
        text = "\n".join(self.table())
        for absent in ("stale-copy", "no-entry-file", ".hidden", "someone/something", "not-there"):
            self.assertNotIn(absent, text)

    def test_find_skill_by_bare_and_namespaced_name(self):
        out = self.sb.code(
            "import skill_roots as s; "
            "print(s.find_skill('alpha').label); print(s.find_skill('renamed:alpha').path.as_posix()); "
            "print(s.find_skill('style-guide').label); print(s.find_skill('/release-notes').plugin); "
            "print(s.find_skill('nobody')); print(s.find_skill('wrong:alpha')); "
            "print(len(s.all_skills(library=False)))").splitlines()
        self.assertEqual(out[0], "alpha")                       # a bare name prefers the personal skill
        self.assertEqual(out[1], (self.lib / "plugins" / "my-plugin" / "skills" / "alpha").as_posix())
        self.assertEqual(out[2:], ["listed:style-guide", "extra", "None", "None", "1"])

    def test_damaged_json_counts_as_no_library(self):
        self.sb.write(self.sb.claude / "plugins" / "known_marketplaces.json", "{ not json")
        self.sb.write(self.sb.claude / "settings.json", "[1, 2, 3]")
        labels = [l.split()[0] for l in self.table()]
        self.assertEqual(labels, ["alpha"])


class EmptySetup(unittest.TestCase):
    def test_no_harness_folder_is_one_plain_line(self):
        sb = Sandbox(self, install=False)
        r = sb.run("skill_roots.py")
        self.assertEqual(r.returncode, 0)
        self.assertEqual(r.stderr, "")
        (line,) = r.stdout.splitlines()
        self.assertTrue(line.startswith("no skills found under "))
        self.assertEqual(sb.tree(sb.home), [])                  # it creates nothing


if __name__ == "__main__":
    unittest.main()
