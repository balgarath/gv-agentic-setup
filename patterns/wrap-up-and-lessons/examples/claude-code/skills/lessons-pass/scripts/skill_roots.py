"""
skill_roots.py: one resolver for where skills live, shared by this skill's scripts.

Skills live in two kinds of place:

  personal  ~/.claude/skills/<skill>/                     bare name, e.g. `release-notes`
  library   <marketplace repo>/<plugin source>/skills/<skill>/
            namespaced label `<plugin>:<skill>`, e.g. `my-bundle:style-guide`

Library roots are every marketplace whose source is a local DIRECTORY, read from
~/.claude/plugins/known_marketplaces.json and from `extraKnownMarketplaces` in
~/.claude/settings.json (both, deduplicated). Within one repo the plugin list
comes from `.claude-plugin/marketplace.json` (each plugin's `source` path); a plugin's
name is `.claude-plugin/plugin.json` `name`, else its folder name.

Never read ~/.claude/plugins/cache: those are pinned snapshots that go stale the
moment the source repo moves on (seen once: the cache was pinned at an older commit
than the source). GitHub-source marketplaces are not scanned; they are not ours to edit.

Library use (standard library only, a recent Python):

  from skill_roots import all_skills, find_skill, library_repos
  for s in all_skills(): print(s.label, s.path)        # personal first, then library
  find_skill("style-guide")                            # bare or namespaced -> Skill or None

Run directly to print the table: `python -I skill_roots.py`.

Reads only the folders and the two JSON files named above; writes nothing, starts
nothing. With none of them present it prints one line saying so and exits 0.
"""
from __future__ import annotations

import json
import os
import sys
from dataclasses import dataclass
from pathlib import Path

CLAUDE_HOME = Path(os.path.expanduser("~")) / ".claude"


@dataclass(frozen=True)
class Skill:
    name: str          # bare folder name: style-guide
    label: str         # how listings show it: style-guide or my-bundle:style-guide
    path: Path         # the skill folder (holds SKILL.md)
    plugin: str = ""   # plugin (bundle) name, "" for personal skills
    repo: Path | None = None   # marketplace source repo, None for personal skills


def _read_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def library_repos(claude_home: Path = CLAUDE_HOME) -> list[Path]:
    """Every directory-source marketplace repo that exists on disk."""
    sources: list[dict] = []
    known = _read_json(claude_home / "plugins" / "known_marketplaces.json")
    sources += [v.get("source") or {} for v in known.values() if isinstance(v, dict)]
    extra = _read_json(claude_home / "settings.json").get("extraKnownMarketplaces") or {}
    if isinstance(extra, dict):
        sources += [v.get("source") or {} for v in extra.values() if isinstance(v, dict)]
    repos: list[Path] = []
    seen: set[str] = set()
    for src in sources:
        if not isinstance(src, dict) or src.get("source") != "directory" or not src.get("path"):
            continue
        p = Path(os.path.expanduser(str(src["path"])))
        key = os.path.normcase(str(p.resolve())) if p.exists() else ""
        if p.is_dir() and key not in seen:
            seen.add(key)
            repos.append(p)
    return repos


def _plugin_dirs(repo: Path) -> list[tuple[str, Path]]:
    found: list[tuple[str, Path]] = []
    seen: set[str] = set()

    def add(name: str, d: Path) -> None:
        key = os.path.normcase(str(d.resolve()))
        if d.is_dir() and key not in seen:
            seen.add(key)
            meta = _read_json(d / ".claude-plugin" / "plugin.json")
            found.append((str(meta.get("name") or name or d.name), d))

    market = _read_json(repo / ".claude-plugin" / "marketplace.json")
    for pl in market.get("plugins") or []:
        if isinstance(pl, dict) and isinstance(pl.get("source"), str):
            add(str(pl.get("name") or ""), (repo / pl["source"]))
    return found


def library_skills(claude_home: Path = CLAUDE_HOME) -> list[Skill]:
    out: list[Skill] = []
    for repo in library_repos(claude_home):
        for plugin, pdir in _plugin_dirs(repo):
            sdir = pdir / "skills"
            if not sdir.is_dir():
                continue
            for d in sorted(p for p in sdir.iterdir() if p.is_dir() and not p.name.startswith(".")):
                out.append(Skill(d.name, f"{plugin}:{d.name}", d, plugin, repo))
    return out


def personal_skills(root: Path | None = None) -> list[Skill]:
    root = root or (CLAUDE_HOME / "skills")
    if not root.is_dir():
        return []
    return [Skill(d.name, d.name, d) for d in sorted(root.iterdir())
            if d.is_dir() and not d.name.startswith(".") and d.name != "__pycache__"
            and (d / "SKILL.md").is_file()]


def all_skills(personal_root: Path | None = None, claude_home: Path = CLAUDE_HOME,
               library: bool = True) -> list[Skill]:
    """Personal skills first, then library skills; a bare name present in both stays listed twice."""
    return personal_skills(personal_root) + (library_skills(claude_home) if library else [])


def find_skill(name: str, personal_root: Path | None = None,
               claude_home: Path = CLAUDE_HOME) -> Skill | None:
    """Resolve a bare (`style-guide`) or namespaced (`my-bundle:style-guide`) name.
    A bare name prefers the personal skill, as the harness's own listing does."""
    name = name.strip().lstrip("/")
    for s in all_skills(personal_root, claude_home):
        if name == s.label or (":" not in name and name == s.name):
            return s
    return None


if __name__ == "__main__":
    if hasattr(sys.stdout, "reconfigure"):
        sys.stdout.reconfigure(encoding="utf-8")
    for r in library_repos():
        print(f"library repo: {r}")
    found = all_skills()
    for s in found:
        print(f"{s.label:<40} {s.path}")
    if not found:
        print(f"no skills found under {CLAUDE_HOME / 'skills'} or in any directory-source marketplace")
