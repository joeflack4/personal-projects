#!/usr/bin/env python3
"""List the skills in README.md's "Project Skills" table, or those new since a date or commit."""
import argparse
import re
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent


def git(*args):
    return subprocess.run(["git", "-C", str(ROOT), *args], check=True,
                          capture_output=True, text=True).stdout


def split_top(text):
    """Split on commas that aren't inside parentheses."""
    parts, depth, cur = [], 0, ""
    for ch in text:
        depth += (ch == "(") - (ch == ")")
        if ch == "," and depth == 0:
            parts.append(cur)
            cur = ""
        else:
            cur += ch
    return [p.strip() for p in parts + [cur] if p.strip()]


def expand(item):
    """'AWS (S3, IAM)' -> AWS, S3, IAM."""
    m = re.fullmatch(r"([^()]+?)\s*\((.*)\)", item)
    if not m:
        return [item]
    return [m.group(1), *(s for part in split_top(m.group(2)) for s in expand(part))]


def parse(readme):
    """Return {project: [skill, ...]} from the Project Skills table."""
    section = re.search(r"^## Project Skills$(.*?)(?=^## |\Z)", readme, re.M | re.S)
    if not section:
        return {}
    projects = {}
    for line in section.group(1).splitlines():
        cells = [c.strip() for c in line.strip().strip("|").split("|")]
        if not line.startswith("|") or len(cells) < 2 or cells[0] == "Project" or set(cells[0]) <= set("-:"):
            continue
        name = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", cells[0])
        projects[name] = list(dict.fromkeys(s for item in split_top(cells[1]) for s in expand(item)))
    return projects


def by_skill(projects):
    """Return {lowercased skill: (skill, [projects])}."""
    skills = {}
    for project, names in projects.items():
        for name in names:
            skills.setdefault(name.lower(), (name, []))[1].append(project)
    return skills


def resolve(since):
    """A YYYY-MM-DD date means the last commit up to the end of that day; anything else is a commit."""
    if re.fullmatch(r"\d{4}-\d{2}-\d{2}", since):
        return git("rev-list", "-1", f"--before={since} 23:59:59", "HEAD").strip()
    return git("rev-parse", "--verify", f"{since}^{{commit}}").strip()


def main():
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--since", help="YYYY-MM-DD or a commit: show only skills new since then")
    args = ap.parse_args()

    now = parse((ROOT / "README.md").read_text())
    if not now:
        sys.exit("No Project Skills table found in README.md")
    skills = by_skill(now)

    if args.since is None:
        for project, names in now.items():
            print(f"{project} ({len(names)}): {', '.join(names)}")
        print(f"\n{len(skills)} distinct skills:")
        for key in sorted(skills):
            name, projects = skills[key]
            print(f"- {name} [{', '.join(projects)}]")
        return

    rev = resolve(args.since)
    old = by_skill(parse(git("show", f"{rev}:README.md"))) if rev else {}
    new = sorted(k for k in skills if k not in old)
    label = f"commit {rev[:7]}" if rev else "before the first commit"
    print(f"{len(new)} new skills since {args.since} ({label}); {len(skills)} in total now.")
    for key in new:
        name, projects = skills[key]
        print(f"- {name} [{', '.join(projects)}]")


if __name__ == "__main__":
    main()
