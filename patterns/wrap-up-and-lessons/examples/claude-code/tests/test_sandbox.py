"""Shared sandbox for the script tests, and the proof that no test touches the real home folder.

Every test builds an invented setup in a temp folder it creates and removes:

  <tmp>/home/.claude/skills/lessons-pass/scripts/   a copy of the four shipped scripts
  <tmp>/home/.claude/...                               invented notes, skills, state
  <tmp>/work/                                          the working folder of every run

The scripts are run as programs, with the home folder of the child process pointed at
<tmp>/home, so `~/.claude` resolves inside the sandbox.
"""
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SHIPPED = Path(__file__).resolve().parent.parent / "skills" / "lessons-pass" / "scripts"
SCRIPTS = ("skill_roots.py", "intake_list.py", "check_values.py", "light_checks.py")
SYLLABLES = ("ba", "ko", "mi", "tu", "re", "lo", "va", "ne", "di", "zu")


def day(ago=0):
    """An ISO date `ago` days before today."""
    return (datetime.date.today() - datetime.timedelta(days=ago)).isoformat()


def word(n):
    """A distinct invented word per number: letters only, never ending in s."""
    a, b, c = n % 10, (n // 10) % 10, (n // 100) % 10
    return SYLLABLES[c] + SYLLABLES[b] + SYLLABLES[a] + "x"


def entry(date, kind="gap", title="a note", *lines):
    """One intake note in the format the wrap-up skill's stub shows."""
    body = "\n".join(lines) if lines else "claim text for " + title
    return "## %s | %s | proposed home: SKILL.md %s\n%s\n\n" % (date, kind, title, body)


def intake(*entries, name="alpha"):
    return "# Intake - %s\n\nDeposit verified findings here.\n\n---\n\n" % name + "".join(entries)


class Sandbox:
    def __init__(self, case, install=True):
        self.tmp = Path(tempfile.mkdtemp(prefix="lessons-test-"))
        case.addCleanup(shutil.rmtree, str(self.tmp), True)
        self.home = self.tmp / "home"
        self.work = self.tmp / "work"
        self.claude = self.home / ".claude"
        self.skills = self.claude / "skills"
        self.home.mkdir()
        self.work.mkdir()
        # install=False: the scripts sit outside the home folder, which stays empty
        base = self.skills if install else self.tmp / "pack" / "skills"
        self.scripts = base / "lessons-pass" / "scripts"
        self.scripts.mkdir(parents=True)
        for name in SCRIPTS:
            shutil.copy(str(SHIPPED / name), str(self.scripts / name))
        self.due = self.claude / "lessons-data" / "pass-due.json"
        env = {k: v for k, v in os.environ.items() if k not in ("HOMEDRIVE", "HOMEPATH")}
        env["HOME"] = env["USERPROFILE"] = str(self.home)
        self.env = env

    def write(self, path, text):
        path = Path(path)
        path.parent.mkdir(parents=True, exist_ok=True)
        if isinstance(text, bytes):
            path.write_bytes(text)
        else:
            path.write_text(text, encoding="utf-8", newline="\n")
        return path

    def skill(self, name, body="Body text.\n", description="Use when testing.", notes=None):
        d = self.skills / name
        self.write(d / "SKILL.md", "---\nname: %s\ndescription: %s\n---\n\n# %s\n\n%s" % (name, description, name, body))
        if notes is not None:
            self.write(d / "INTAKE.md", notes)
        return d

    def set_constant(self, script, old, new):
        """Edit one line of the sandbox copy, the way a reader sets a constant."""
        p = self.scripts / script
        text = p.read_text(encoding="utf-8")
        if text.count(old) != 1:
            raise AssertionError("%s: expected exactly one %r" % (script, old))
        p.write_text(text.replace(old, new), encoding="utf-8", newline="\n")

    def run(self, script, *args, cwd=None):
        r = subprocess.run([sys.executable, "-I", str(self.scripts / script), *map(str, args)],
                           capture_output=True, text=True, encoding="utf-8", errors="replace",
                           env=self.env, cwd=str(cwd or self.work), timeout=120)
        if "Traceback" in r.stderr:
            raise AssertionError("%s ended in a traceback:\n%s" % (script, r.stderr))
        return r

    def code(self, snippet):
        """Run a snippet with the sandbox scripts importable; returns stdout."""
        pre = "import sys; sys.path.insert(0, %r); " % str(self.scripts)
        r = subprocess.run([sys.executable, "-I", "-c", pre + snippet], capture_output=True, text=True,
                           encoding="utf-8", errors="replace", env=self.env, cwd=str(self.work), timeout=120)
        if r.returncode != 0:
            raise AssertionError(r.stderr)
        return r.stdout

    def due_doc(self, path=None):
        return json.loads(Path(path or self.due).read_text(encoding="utf-8"))

    def due_rows(self, path=None):
        return {r["scope"]: r for r in self.due_doc(path)["due"]}

    def tree(self, root):
        return sorted(p.relative_to(root).as_posix() for p in Path(root).rglob("*") if p.is_file())


class HomeIsolation(unittest.TestCase):
    def test_every_home_path_resolves_inside_the_sandbox(self):
        sb = Sandbox(self)
        out = sb.code("import pathlib, intake_list, skill_roots, light_checks; "
                      "print(pathlib.Path.home()); print(intake_list.CLAUDE_HOME); print(intake_list.DUE_FILE); "
                      "print(intake_list.REGISTRY); print(skill_roots.CLAUDE_HOME); print(light_checks.CLAUDE_HOME); "
                      "print(light_checks.PROJECTS_DIR)")
        paths = [Path(l) for l in out.splitlines() if l.strip()]
        self.assertEqual(len(paths), 7)
        inside = sb.tmp.resolve()
        for p in paths:
            self.assertIn(inside, p.resolve().parents, "%s is outside the sandbox" % p)
        # and the sandbox itself is not the home folder of this test process
        self.assertNotEqual(Path(os.path.expanduser("~")).resolve(), sb.home.resolve())

    def test_default_state_file_lands_in_the_sandbox_home(self):
        sb = Sandbox(self)
        r = sb.run("intake_list.py", "--counts")
        self.assertEqual(r.returncode, 0)
        self.assertTrue(sb.due.is_file())
        self.assertIn(sb.tmp.resolve(), sb.due.resolve().parents)


if __name__ == "__main__":
    unittest.main()
