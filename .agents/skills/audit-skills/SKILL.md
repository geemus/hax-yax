---
name: audit-skills
description: >
  Audits a whole skill library: validates each skill's structure, then checks
  across skills for trigger conflicts, redundancy, workflow gaps, and broken
  composition chains, auto-fixing and committing minor structural issues.
  TRIGGER when: user asks to audit skills, check skill coverage, validate all
  skills, find gaps in skills, check for trigger conflicts, or health-check the
  skill library.
  DO NOT TRIGGER when: user asks to evaluate a single skill (use review-skill);
  or to create, update, rename, or delete a skill (use upsert-skill).
license: Apache-2.0
metadata:
  author: geemus
  version: "1.4"
---

# Audit Skills

Produces a two-pass health report on a skill library: structural validation per skill, then cross-skill analysis. It may change files: it applies minor structural fixes and commits them before reporting.

## Instructions

### Setup

1. Audit the library at the path the user gives; default to `.agents/skills/` under the repo root (the current worktree root).
2. Read `references/checks.md`. It holds every check, its severity, the auto-fix rules, and the report format. The steps below say when to run each part; `checks.md` says how.

### Pass 1 — Structural validation

1. Find every `SKILL.md` one level below the library path (`<library>/*/SKILL.md`).
2. Run the **Structural Checks** in `checks.md` on each skill.
3. Apply the **Auto-Fix Rules** in `checks.md`, only to skills in the current repository: the fixes get committed, so they must land in a repo the user works in. Record each fix for the summary so the user can see what the commit changed.
4. If you applied auto-fixes, commit them with the `create-commit` skill before writing the report, so the report describes the fixed state. If the current branch is the default branch, ask before committing. Use one commit for all fixes:
   - One skill: `fix(<skill-name>): correct minor structural issues`
   - Several skills: `fix: correct minor structural issues across N skills`

### Pass 2 — Cross-skill analysis

Run after Pass 1, because these checks compare all skills at once. Run each **Cross-Skill Check** in `checks.md`:

1. Trigger conflicts
2. Redundancy
3. Workflow coverage
4. Composition gaps
5. Naming consistency

### Report

1. Build the report in the order **Report Format** in `checks.md` gives: structural findings, cross-skill findings, coverage map, summary.
2. Format every finding with the `format-review-comments` skill, using the severity `checks.md` gives for that check.
3. Apply the `refine-prose` skill to the report, then present it to the user.

## Examples

**Invocation:**
```
/audit-skills
```
or in natural language:
```
audit my skills
```

**Sample trigger-conflict finding:**

```
a. suggestion: review-skill and audit-skills both trigger on "audit skills"

Both skills list "audit" as a trigger word. Add DO NOT TRIGGER
disambiguation to clarify that review-skill evaluates a single skill
while audit-skills produces a full library health report.
```

**Sample structural finding:**

```
b. issue (blocking): `review-skill` name field does not match directory

The `name` frontmatter field reads "review_skill" but the directory is
named "review-skill". Rename the frontmatter value to "review-skill".
```
