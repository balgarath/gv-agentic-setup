"""Tests for the four scripts in scripts/: context_audit.py, reach_audit.py, tool_usage.py
and skill_roots.py.

Run from the example folder:  python -m unittest discover -s tests
All data is invented and written to a temp folder that each test removes. The scripts run
with HOME and USERPROFILE pointed there, so nothing reads your real home folder. No network.
Timestamps are computed at run time; no test depends on the calendar.
"""
import datetime
import json
import os
import shutil
import subprocess
import sys
import tempfile
import unittest

sys.dont_write_bytecode = True   # importing skill_roots below must leave no __pycache__ in scripts/

HERE = os.path.dirname(os.path.abspath(__file__))
SCRIPTS = os.path.join(HERE, "..", "scripts")
RUN_START = datetime.datetime.now(datetime.timezone.utc) - datetime.timedelta(hours=1)


def setUpModule():
    # The test loader compiled this file before the line above ran; take that cache away too.
    unittest.addModuleCleanup(shutil.rmtree, os.path.join(HERE, "__pycache__"), ignore_errors=True)


def stamp(seconds):
    """An ISO time `seconds` after the start of the invented run."""
    return (RUN_START + datetime.timedelta(seconds=seconds)).strftime("%Y-%m-%dT%H:%M:%S.000Z")


def at(seconds, record):
    return dict(record, timestamp=stamp(seconds))


def write_jsonl(path, records):
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path, "w", encoding="utf-8") as f:
        for r in records:
            f.write(json.dumps(r) + "\n")


def user(text):
    return {"type": "user", "message": {"content": text}}


def turn(tokens, mid, content=None):
    """One assistant transcript line whose usage record adds up to `tokens` input tokens."""
    return {
        "type": "assistant",
        "message": {
            "id": mid,
            "usage": {
                "input_tokens": tokens // 2,
                "cache_read_input_tokens": tokens // 2,
                "cache_creation_input_tokens": 0,
            },
            "content": content or [{"type": "text", "text": "working"}],
        },
    }


def call(name, tool_id="", **inp):
    return {"type": "tool_use", "id": tool_id, "name": name, "input": inp}


def result(tool_id, text, is_error=False):
    return {"type": "user", "message": {"content": [
        {"type": "tool_result", "tool_use_id": tool_id, "content": text, "is_error": is_error}]}}


def make_subagent(run_dir, agent_id, agent_type, records, prompt="do the task"):
    sub = os.path.join(run_dir, "subagents")
    first = records[0] if records and records[0].get("type") == "user" and prompt is None else None
    write_jsonl(os.path.join(sub, f"agent-{agent_id}.jsonl"),
                records if first else [user(prompt)] + records)
    with open(os.path.join(sub, f"agent-{agent_id}.meta.json"), "w", encoding="utf-8") as f:
        json.dump({"agentType": agent_type, "model": "test-model", "description": "demo task"}, f)


def table_rows(text, first_header):
    """Rows of the markdown table whose first header cell is `first_header`, as dicts."""
    lines = text.splitlines()
    for i, line in enumerate(lines):
        if line.startswith("| " + first_header + " |"):
            head = [c.strip() for c in line.strip("|").split("|")]
            rows = []
            for row in lines[i + 2:]:
                if not row.startswith("|"):
                    break
                rows.append(dict(zip(head, [c.strip() for c in row.strip("|").split("|")])))
            return rows
    raise AssertionError("no table starting with %r in:\n%s" % (first_header, text))


class ScriptTestCase(unittest.TestCase):
    def setUp(self):
        self.home = tempfile.mkdtemp(prefix="audit-test-home-")
        self.addCleanup(shutil.rmtree, self.home, ignore_errors=True)
        self.env = dict(os.environ, HOME=self.home, USERPROFILE=self.home)
        self.projects = os.path.join(self.home, ".claude", "projects")
        self.proj = os.path.join(self.projects, "proj-demo")

    def run_script(self, name, *args):
        return subprocess.run(
            [sys.executable, "-I", os.path.join(SCRIPTS, name), *args],
            capture_output=True, text=True, encoding="utf-8", env=self.env, cwd=self.home,
        )

    def assert_no_transcripts(self, r):
        self.assertNotEqual(r.returncode, 0, "an empty result must not exit 0")
        self.assertIn("no transcripts found under", r.stderr)
        self.assertEqual(r.stdout.strip(), "", "no empty table may be printed")


class TestContextAuditDefault(ScriptTestCase):
    """The default mode: start size, split, re-read share, sufficiency, hook health."""

    def make_run(self):
        main = [
            {"type": "attachment", "attachment": {"type": "instructions", "files": [
                {"type": "User", "content": "g" * 4000},      # global file: 4000 chars -> 1000
                {"type": "Project", "content": "p" * 2000},   # project file: 2000 chars -> 500
            ]}},
            {"type": "attachment", "attachment": {"type": "skill_listing", "content": "s" * 1200}},
            at(1, {"type": "attachment", "attachment": {
                "type": "hook_success", "hookEvent": "SessionStart", "content": "r" * 800}}),
            at(2, {"type": "attachment", "attachment": {
                "type": "hook_non_blocking_error", "hookEvent": "UserPromptSubmit",
                "command": "node hooks/relative-path-hook.js", "exitCode": 1}}),
            user("d" * 400),                                   # first message: 400 chars -> 100
            turn(20_000, "m1"), turn(30_000, "m2"), turn(50_000, "m3"),
        ]
        write_jsonl(os.path.join(self.proj, "run-0001.jsonl"), main)
        make_subagent(os.path.join(self.proj, "run-0001"), "alphaagent", "worker", [
            turn(8_000, "s1"), turn(12_000, "s2"),
            turn(12_000, "s3", [call("SubagentHandback",
                                     message="STATUS: NEEDS_CONTEXT - the brief names no input file")]),
        ], prompt="summarise the notes")

    def test_start_split_and_reread_share(self):
        self.make_run()
        r = self.run_script("context_audit.py", "--project", "proj-demo")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("# context_audit: 1 main threads, 1 subagents", r.stdout)
        rows = {x["type"]: x for x in table_rows(r.stdout, "type")}
        main = rows["main"]
        self.assertEqual(main["n"], "1")
        self.assertEqual(main["median base"], "20000")        # the FIRST request, not the largest
        self.assertEqual(main["median turns"], "3")
        self.assertEqual(main["base x turns share"], "60%")   # 20000 x 3 / (20000 + 30000 + 50000)
        self.assertEqual(main["global CLAUDE.md"], "1000")
        self.assertEqual(main["project CLAUDE.md"], "500")
        self.assertEqual(main["skill listing"], "300")
        self.assertEqual(main["dispatch"], "100")
        self.assertEqual(main["tools+harness"], "18100")      # base minus every measured part
        worker = rows["worker"]
        self.assertEqual(worker["median base"], "8000")
        self.assertEqual(worker["base x turns share"], "75%")  # 8000 x 3 / 32000
        agents = {x["type"]: x for x in table_rows(r.stdout, "session")}
        self.assertEqual(agents["main"]["base"], "20000")
        self.assertEqual(agents["main"]["re-read share"], "60%")
        self.assertEqual(agents["worker"]["status"], "NEEDS_CONTEXT")

    def test_missing_context_return_is_listed(self):
        self.make_run()
        r = self.run_script("context_audit.py", "--project", "proj-demo")
        self.assertIn("- NEEDS_CONTEXT / BLOCKED hand-backs: worker/alphaage NEEDS_CONTEXT", r.stdout)
        self.assertIn("- Hand-back status words: NEEDS_CONTEXT 1", r.stdout)

    def test_hook_output_and_hook_errors(self):
        self.make_run()
        r = self.run_script("context_audit.py", "--project", "proj-demo")
        hooks = {x["hook event"]: x for x in table_rows(r.stdout, "hook event")}
        self.assertEqual(hooks["SessionStart"]["chars"], "800")
        self.assertEqual(hooks["SessionStart"]["~tokens"], "200")
        # the failing command is quoted so the reader can find the hook
        self.assertIn("- UserPromptSubmit x1: `node hooks/relative-path-hook.js` | exit 1", r.stdout)

    def test_agent_type_filter_and_json(self):
        self.make_run()
        r = self.run_script("context_audit.py", "--project", "proj-demo", "--no-main", "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        data = json.loads(r.stdout)
        self.assertEqual([(a["type"], a["base"], a["turns"]) for a in data], [("worker", 8000, 3)])

    def test_records_of_another_thread_do_not_count_as_this_threads_start(self):
        self.make_run()
        path = os.path.join(self.proj, "run-0001.jsonl")
        with open(path, encoding="utf-8") as f:
            lines = f.read().splitlines()
        # a record flagged as a subagent's, sitting inside the main file, before the real first message
        stray = json.dumps({"type": "user", "isSidechain": True, "message": {"content": "z" * 8000}})
        lines.insert(4, stray)
        with open(path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines) + "\n")
        r = self.run_script("context_audit.py", "--project", "proj-demo")
        main = {x["type"]: x for x in table_rows(r.stdout, "type")}["main"]
        self.assertEqual(main["dispatch"], "100")

    def test_preloads_that_did_not_arrive_are_marked_missing(self):
        agents = os.path.join(self.home, ".claude", "agents")
        os.makedirs(agents)
        with open(os.path.join(agents, "worker.md"), "w", encoding="utf-8") as f:
            f.write("---\nname: worker\nskills: demo-skill, absent-skill\n---\nBody\n")
        make_subagent(os.path.join(self.proj, "run-0006"), "p1q2r3s4t5", "worker", [
            user("Base directory for this skill: /fake/skills/demo-skill/"),
            turn(4_000, "q1"), turn(5_000, "q2"), turn(5_000, "q3"),
        ])
        r = self.run_script("context_audit.py", "--project", "proj-demo", "--no-main", "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        (agent,) = json.loads(r.stdout)
        self.assertEqual(agent["preloads"], {"demo-skill": True, "absent-skill": False})
        r = self.run_script("context_audit.py", "--project", "proj-demo", "--no-main")
        self.assertIn("demo-skill,absent-skill!MISSING", r.stdout)

    def test_a_run_writes_nothing_beside_the_scripts(self):
        cache = os.path.join(SCRIPTS, "__pycache__")
        shutil.rmtree(cache, ignore_errors=True)
        self.addCleanup(shutil.rmtree, cache, ignore_errors=True)
        self.make_run()
        r = self.run_script("context_audit.py", "--project", "proj-demo")   # imports the other two
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertFalse(os.path.exists(cache), "the scripts say read-only: no bytecode cache")

    def test_run_can_be_named_by_id_prefix(self):
        self.make_run()
        r = self.run_script("context_audit.py", "run-00")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("# context_audit: 1 main threads, 1 subagents", r.stdout)


class TestContextAuditTrack(ScriptTestCase):
    def make_run(self):
        make_subagent(os.path.join(self.proj, "run-0002"), "bravoagent", "worker", [
            at(0, user("build the report")),
            at(5, turn(10_000, "t1", [call("Bash", command="python run_checks.py --fast")])),
            at(10, user("ok")),
            at(14, turn(40_000, "t2", [call("Write", file_path="out.txt", content="w" * 100),
                                       call("Edit", file_path="out.txt", old_string="o" * 30,
                                            new_string="n" * 20),
                                       call("Bash", command="ls")])),
            at(20, user("ok")),
            at(28, turn(120_000, "t3")),
        ], prompt=None)

    def test_track_row_for_one_run(self):
        self.make_run()
        r = self.run_script("context_audit.py", "--track", "--project", "proj-demo",
                            "--count-cmd", "run_checks", "run-0002")
        self.assertEqual(r.returncode, 0, r.stderr)
        (row,) = table_rows(r.stdout, "agent")
        self.assertEqual(row["agent"], "bravoage")
        self.assertEqual(row["type"], "worker")
        self.assertEqual(row["task"], "demo task")
        self.assertEqual((row["start"], row["peak"]), ("10K", "120K"))
        self.assertEqual((row["turns"], row["calls"]), ("3", "4"))
        self.assertEqual(row["wall min"], "0.5")
        self.assertEqual(row["counted cmds"], "1")             # only the command naming run_checks
        self.assertEqual(row["Write/Edit chars"], "100/50")   # Edit counts old and new text
        # seconds from each tool result to the next model turn, by context size at that turn
        self.assertEqual(row["s/turn by ctx"], "<100K:4.5s(n2) 100-200K:8.0s(n1)")

    def test_track_baseline_counts_nothing_without_count_cmd(self):
        self.make_run()
        r = self.run_script("context_audit.py", "--track", "--baseline", "--project", "proj-demo")
        self.assertEqual(r.returncode, 0, r.stderr)
        (row,) = table_rows(r.stdout, "agent")
        self.assertEqual(row["counted cmds"], "0")
        self.assertEqual(row["peak"], "120K")


class TestContextAuditPeaks(ScriptTestCase):
    def test_peaks_table_per_agent_type(self):
        run = os.path.join(self.proj, "run-0003")
        make_subagent(run, "charlieagent", "worker", [turn(10_000, "a1"), turn(50_000, "a2")])
        make_subagent(run, "deltaagent", "worker", [turn(20_000, "b1"), turn(150_000, "b2")])
        r = self.run_script("context_audit.py", "--peaks", "--project", "proj-demo")
        self.assertEqual(r.returncode, 0, r.stderr)
        # median start (10K, 20K) -> 15K; peaks (50K, 150K) -> median 100K, p90 150K, max 150K.
        # p90 can never be below the median.
        self.assertIn("| worker | 2 | 15K | 100K | 150K | 150K | 2 |", r.stdout)
        self.assertIn("Top 12 peaks:", r.stdout)

    def test_peaks_refuses_to_run_without_a_project(self):
        r = self.run_script("context_audit.py", "--peaks")
        self.assertNotEqual(r.returncode, 0)
        self.assertIn("--peaks needs --project", r.stderr)


class TestNothingFound(ScriptTestCase):
    """An unknown project or an empty result is an error, never an empty table."""

    def setUp(self):
        super().setUp()
        # one real run, so "nothing found" is about the wrong name, not an empty home
        make_subagent(os.path.join(self.proj, "run-0004"), "echoagent", "worker",
                      [turn(5_000, "n1"), turn(6_000, "n2"), turn(7_000, "n3")])
        write_jsonl(os.path.join(self.proj, "run-0004.jsonl"), [user("go"), turn(9_000, "k1")])

    def test_context_audit_default_mode(self):
        self.assert_no_transcripts(self.run_script("context_audit.py", "--project", "no-such-project"))
        self.assert_no_transcripts(self.run_script("context_audit.py", "no-such-id"))
        future = (datetime.date.today() + datetime.timedelta(days=3)).isoformat()
        self.assert_no_transcripts(
            self.run_script("context_audit.py", "--project", "proj-demo", "--since", future))

    def test_context_audit_peaks(self):
        self.assert_no_transcripts(
            self.run_script("context_audit.py", "--peaks", "--project", "no-such-project"))

    def test_context_audit_peaks_names_the_empty_project_among_several(self):
        r = self.run_script("context_audit.py", "--peaks", "--project", "proj-demo,no-such-project")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("no transcripts found under", r.stderr)
        self.assertIn("no-such-project", r.stderr)

    def test_context_audit_track(self):
        self.assert_no_transcripts(self.run_script(
            "context_audit.py", "--track", "--baseline", "--project", "no-such-project"))
        self.assert_no_transcripts(self.run_script("context_audit.py", "--track", "no-such-id"))
        self.assert_no_transcripts(self.run_script(
            "context_audit.py", "--track", "--baseline", "--project", "proj-demo", "--type", "no-such-type"))

    def test_reach_audit(self):
        r = self.run_script("reach_audit.py", "no-such-prefix")
        self.assertIn("no session matches", r.stderr)
        self.assert_no_transcripts(r)
        self.assert_no_transcripts(self.run_script("reach_audit.py", "--project", "no-such-project"))

    def test_tool_usage(self):
        self.assert_no_transcripts(
            self.run_script("tool_usage.py", "--tool", ".*", "--project", "no-such-project"))
        self.assert_no_transcripts(
            self.run_script("tool_usage.py", "--tool", ".*", "--agent-type", "no-such-type"))

    def test_the_real_run_is_found(self):
        r = self.run_script("context_audit.py", "--project", "proj-demo")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("1 main threads, 1 subagents", r.stdout)


class TestReachAudit(ScriptTestCase):
    def test_base_tokens_and_preloaded_skill(self):
        run = os.path.join(self.proj, "run-0005")
        records = [
            # A skill body injected before the first assistant turn counts as a preload.
            user("Base directory for this skill: /fake/skills/demo-skill/"),
            turn(3_500, "c1"),
            turn(7_000, "c2", [call("Skill", skill="invoked-skill")]),
            turn(7_100, "c3"),
        ]
        make_subagent(run, "foxtrotagent", "worker", records, prompt="summarise notes.md")
        r = self.run_script("reach_audit.py", run)
        self.assertEqual(r.returncode, 0, r.stderr)
        (row,) = table_rows(r.stdout, "agent")
        self.assertEqual(row["type"], "worker")
        self.assertEqual(row["base tok"], "3500")           # base = FIRST usage record
        self.assertEqual(row["skills loaded (P=prompted, S=self, pre=preloaded)"],
                         "demo-skill[S,pre], invoked-skill[S]")

    def make_skill_and_two_readers(self):
        skill = os.path.join(self.home, ".claude", "skills", "demo-skill")
        os.makedirs(os.path.join(skill, "references"))
        for rel in ("SKILL.md", "top.md", "references/guide.md", "references/unused.md"):
            with open(os.path.join(skill, *rel.split("/")), "w", encoding="utf-8") as f:
                f.write("# invented\n")
        fwd = skill.replace(os.sep, "/")
        run = os.path.join(self.proj, "run-0006")
        # Reader one was told the file name; its paths use forward slashes.
        make_subagent(run, "golfagent", "worker", [
            turn(4_000, "r1", [call("Skill", skill="demo-skill")]),
            turn(5_000, "r2", [call("Read", file_path=fwd + "/references/guide.md"),
                               call("Read", file_path=fwd + "/SKILL.md")]),
            turn(6_000, "r3"),
        ], prompt="Follow references/guide.md of demo-skill, then report.")
        # Reader two was told nothing; its paths use backslashes and one read is a shell command.
        make_subagent(run, "hotelagent", "worker", [
            turn(4_000, "q1", [call("Skill", skill="demo-skill")]),
            turn(5_000, "q2", [call("Read", file_path="home\\.claude\\skills\\demo-skill\\references\\guide.md"),
                               call("Bash", command="cat ~/.claude/skills/demo-skill/top.md")]),
            turn(6_000, "q3"),
        ], prompt="tidy the notes")
        return run

    def test_named_and_self_initiated_reads_and_the_unread_list(self):
        run = self.make_skill_and_two_readers()
        r = self.run_script("reach_audit.py", run, "--skill", "demo-skill", "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        s = json.loads(r.stdout)["summary"]
        self.assertEqual(s["agents"], 2)
        self.assertEqual(s["skill_load"]["demo-skill"],
                         {"agents": 2, "rate": 1.0, "prompted": 1, "self_initiated": 1})
        # a file in a subfolder, read by both, named in one dispatch only
        self.assertEqual(s["file_read"]["demo-skill\\references\\guide.md"],
                         {"agents": 2, "rate": 1.0, "prompted": 1, "self_initiated": 1})
        self.assertEqual(s["file_read"]["demo-skill\\SKILL.md"],
                         {"agents": 1, "rate": 0.5, "prompted": 0, "self_initiated": 1})
        self.assertEqual(s["file_read"]["demo-skill\\top.md"],
                         {"agents": 1, "rate": 0.5, "prompted": 0, "self_initiated": 1})
        # only the file nobody opened is unread: the subfolder file that was read is not listed
        self.assertEqual(s["unread_files"], {"demo-skill": ["references\\unused.md"]})

    def test_unread_list_in_the_printed_report(self):
        run = self.make_skill_and_two_readers()
        r = self.run_script("reach_audit.py", run, "--skill", "demo-skill")
        self.assertEqual(r.returncode, 0, r.stderr)
        tail = r.stdout.split("## Files on disk never read")[1].split("##")[0].strip()
        self.assertEqual(tail, "- demo-skill: references\\unused.md")
        files = {x["file"]: x for x in table_rows(r.stdout, "file")}
        self.assertEqual(files["demo-skill\\references\\guide.md"]["prompted"], "1")
        self.assertEqual(files["demo-skill\\references\\guide.md"]["self-initiated"], "1")


class TestToolUsage(ScriptTestCase):
    def setUp(self):
        super().setUp()
        write_jsonl(os.path.join(self.proj, "run-0007.jsonl"), [
            user("go"),
            turn(9_000, "u1", [call("Read", "m-1", file_path="notes.md")]),
            result("m-1", "fine"),
        ])
        run = os.path.join(self.proj, "run-0007")
        make_subagent(run, "indiaagent", "worker", [
            at(10, turn(5_000, "w1", [call("Bash", "w-1", command="git -C repo status 2>&1")])),
            at(13, result("w-1", "Exit code 1\nnot a repository")),
            at(20, turn(6_000, "w2", [call("Read", "w-2", file_path="a.md"),
                                      call("Read", "w-3", file_path="b.md")])),
            at(21, result("w-2", "text")),
            # a replay record: the same tool_use again, which must not be counted twice
            {"type": "api-request-blob", "message": {"content": [call("Read", "w-2", file_path="a.md")]}},
        ])
        make_subagent(run, "julietagent", "reviewer", [
            turn(5_000, "grepturn", [call("Grep", "v-1", pattern="TODO")]),
        ])

    def tool_usage(self, *args):
        r = self.run_script("tool_usage.py", *args, "--json")
        self.assertEqual(r.returncode, 0, r.stderr)
        return json.loads(r.stdout)

    def test_calls_per_tool_for_one_agent_type(self):
        d = self.tool_usage("--tool", ".*", "--agent-type", "worker")
        self.assertEqual(d["scanned"], 1)
        self.assertEqual(d["calls"], 3)
        self.assertEqual(d["by_type"], {"worker": 3})
        self.assertEqual(d["top"], [["Read", 2], ["Bash", 1]])
        self.assertEqual(d["error_looking"], 1)
        self.assertEqual(d["wall"]["max_s"], 3)

    def test_calls_by_agent_type(self):
        d = self.tool_usage("--tool", ".*")
        self.assertEqual(d["scanned"], 3)
        self.assertEqual(d["by_type"], {"worker": 3, "main": 1, "reviewer": 1})

    def test_preset_and_cmd_regex_count_shell_commands(self):
        d = self.tool_usage("git")
        self.assertEqual((d["calls"], d["by_type"]), (1, {"worker": 1}))
        self.assertEqual(d["top"], [["status", 1]])            # the subcommand names the call
        self.assertEqual(d["flags"], {"-C": 1, "2>&1": 1})
        d = self.tool_usage("--cmd", "run_checks")
        self.assertEqual((d["scanned"], d["calls"]), (3, 0))   # scanned, and really unused

    def test_printed_report(self):
        r = self.run_script("tool_usage.py", "--tool", "Read")
        self.assertEqual(r.returncode, 0, r.stderr)
        self.assertIn("scanned 3 transcripts; calls 3 in 2 of them", r.stdout)
        self.assertIn("by agent type: {'worker': 2, 'main': 1}", r.stdout)


class TestSkillRoots(unittest.TestCase):
    def setUp(self):
        sys.path.insert(0, SCRIPTS)
        self.addCleanup(sys.path.remove, SCRIPTS)
        self.tmp = tempfile.mkdtemp(prefix="skillroots-test-")
        self.addCleanup(shutil.rmtree, self.tmp, ignore_errors=True)

    def make_home_with_marketplace(self):
        from pathlib import Path
        home = Path(self.tmp)
        claude_home = home / "claude-home"
        # one personal skill
        (claude_home / "skills" / "alpha").mkdir(parents=True)
        (claude_home / "skills" / "alpha" / "SKILL.md").write_text("# alpha\n", encoding="utf-8")
        # one directory-source marketplace repo with one plugin
        repo = home / "market-repo"
        (repo / ".claude-plugin").mkdir(parents=True)
        (repo / ".claude-plugin" / "marketplace.json").write_text(
            json.dumps({"plugins": [{"name": "my-plugin", "source": "plugins/my-plugin"}]}),
            encoding="utf-8")
        (repo / "plugins" / "my-plugin" / "skills" / "beta").mkdir(parents=True)
        (repo / "plugins" / "my-plugin" / "skills" / "beta" / "SKILL.md").write_text(
            "# beta\n", encoding="utf-8")
        (claude_home / "plugins").mkdir(parents=True)
        (claude_home / "plugins" / "known_marketplaces.json").write_text(
            json.dumps({"market": {"source": {"source": "directory", "path": str(repo)}}}),
            encoding="utf-8")
        return claude_home

    def test_personal_and_library_skills_found(self):
        import skill_roots
        claude_home = self.make_home_with_marketplace()
        labels = [s.label for s in skill_roots.all_skills(
            personal_root=claude_home / "skills", claude_home=claude_home)]
        self.assertEqual(labels, ["alpha", "my-plugin:beta"])

    def test_find_skill_bare_and_namespaced(self):
        import skill_roots
        claude_home = self.make_home_with_marketplace()
        for name in ("beta", "my-plugin:beta"):
            s = skill_roots.find_skill(name, personal_root=claude_home / "skills",
                                       claude_home=claude_home)
            self.assertIsNotNone(s, name)
            self.assertEqual(s.label, "my-plugin:beta")
            self.assertEqual(s.path.name, "beta")
            self.assertIn("market-repo", s.path.parts)        # the source repo, not a cache
        self.assertIsNone(skill_roots.find_skill("no-such-skill",
                                                 personal_root=claude_home / "skills",
                                                 claude_home=claude_home))

    def test_json_files_of_the_wrong_shape_are_ignored(self):
        import skill_roots
        claude_home = self.make_home_with_marketplace()
        (claude_home / "plugins" / "known_marketplaces.json").write_text("[]", encoding="utf-8")
        (claude_home / "settings.json").write_text("[1, 2]", encoding="utf-8")
        labels = [s.label for s in skill_roots.all_skills(
            personal_root=claude_home / "skills", claude_home=claude_home)]
        self.assertEqual(labels, ["alpha"])


if __name__ == "__main__":
    unittest.main()
