.PHONY: skills skills-diff

# Every skill per project, and the deduplicated total, from README.md's "Project Skills" table.
skills:
	@python3 scripts/skills.py

# Skills new since a date or commit, with their projects: make skills-diff SINCE=2026-12-01
skills-diff:
	@test -n "$(SINCE)" || { echo "Usage: make skills-diff SINCE=<YYYY-MM-DD or commit>"; exit 1; }
	@python3 scripts/skills.py --since "$(SINCE)"
