"""Install the skills in `skills/` into agent skill folders (Claude Code, Codex, Antigravity, Cursor, ...).

Usage:
    uv run --no-project python -I install.py --project <project-repo>           # .claude/skills + .agents/skills
    uv run --no-project python -I install.py --project <repo> --agents claude,codex
    uv run --no-project python -I install.py --global --agents claude,antigravity  # user folders
    uv run --no-project python -I install.py --project <repo> --dry-run         # show only

An existing skill with the same name is replaced; the old copy is moved to a `skills-backup/<time>/`
folder next to the skills folder, so agents never load two copies.
"""

from __future__ import annotations

import argparse
import shutil
import sys
import time
from pathlib import Path

HERE = Path(__file__).resolve().parent
SKILLS = HERE / "skills"

# Skill folder per agent: (project, global). Checked December 2026.
AGENTS = {
    "claude": (".claude/skills", "~/.claude/skills"),
    "codex": (".agents/skills", "~/.agents/skills"),
    "antigravity": (".agents/skills", "~/.gemini/config/skills"),
    "cursor": (".agents/skills", "~/.cursor/skills"),
    "gemini": (".agents/skills", "~/.gemini/skills"),
}
DEFAULT = ["claude", "codex", "antigravity"]


def main() -> None:
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    where = ap.add_mutually_exclusive_group(required=True)
    where.add_argument("--project", type=Path, help="root of the target project repo")
    where.add_argument("--global", dest="glob", action="store_true", help="install into user folders")
    ap.add_argument("--agents", default=",".join(DEFAULT), help=f"comma-separated agents: {', '.join(AGENTS)}")
    ap.add_argument("--dry-run", action="store_true")
    args = ap.parse_args()

    agents = [a.strip().lower() for a in args.agents.split(",") if a.strip()]
    unknown = [a for a in agents if a not in AGENTS]
    if unknown:
        sys.exit(f"Unknown agent: {', '.join(unknown)}. Choices: {', '.join(AGENTS)}")

    targets: list[Path] = []
    for a in agents:
        proj, glob = AGENTS[a]
        base = Path(glob).expanduser() if args.glob else args.project.resolve() / proj
        if base not in targets:
            targets.append(base)

    skills = [p for p in sorted(SKILLS.iterdir()) if (p / "SKILL.md").is_file()]
    stamp = time.strftime("%Y%m%d-%H%M%S")
    for base in targets:
        for skill in skills:
            dest = base / skill.name
            print(f"{'[dry-run] ' if args.dry_run else ''}{skill.name} -> {dest}")
            if args.dry_run:
                continue
            base.mkdir(parents=True, exist_ok=True)
            if dest.exists():
                backup = base.parent / "skills-backup" / stamp
                backup.mkdir(parents=True, exist_ok=True)
                dest.rename(backup / skill.name)
            shutil.copytree(skill, dest, ignore=shutil.ignore_patterns("__pycache__", "*.pyc"))
    if not args.dry_run:
        print("Done. Start a new agent session so the skill is picked up.")


if __name__ == "__main__":
    main()
