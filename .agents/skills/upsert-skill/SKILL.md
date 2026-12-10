---
name: upsert-skill
description: >
  Creates, updates, renames, and deletes reusable agent skills stored under
  .agents/skills/. Use when the user wants to add, modify, rename, or remove a
  skill — also triggered by "create a new skill", "set up a skill", "edit this
  skill", "rename a skill", or "remove a skill".
  DO NOT TRIGGER when: the user asks to review, evaluate, or critique a skill
  for quality (use review-skill instead); or to list, validate, or audit the
  skill library, or check for trigger conflicts (use audit-skills instead).
license: Apache-2.0
metadata:
  author: geemus
  version: "1.9"
---

# Upsert Skill

Creates, updates, renames, and deletes reusable skills stored under `.agents/skills/`. The format rules live in `references/skill-format.md`; read it before creating a skill or changing its frontmatter.

## Instructions

### Creating a skill

1. Choose a name that passes the `name` rules in `references/skill-format.md` and is unique under `.agents/skills/`
2. Create the directory: `.agents/skills/<skill-name>/`
3. Create `SKILL.md` with the required frontmatter: `name` (matching the directory) and a `description` that follows the `description` rules and Natural Language Triggers section in `references/skill-format.md`
4. Omit `allowed-tools` unless the user explicitly requests tool restrictions
5. Write the body as described under Markdown Body in `references/skill-format.md`, giving the reason behind each rule that isn't self-evident
6. Verify plugin self-containment: re-read the skill imagining no access to this repository's `AGENTS.md`, and move any guidance it needs into `SKILL.md` or a `references/` file shipped with the skill
7. Add `scripts/`, `references/`, or `assets/` only for content too large to inline, as described under Progressive Disclosure Levels in `references/skill-format.md`
8. Apply the `refine-prose` skill to the `description` and the body before saving
9. Update any repository docs that list or describe skills, such as `AGENTS.md`, `README.md`, or `CHANGELOG.md`, if they exist
10. Commit via the `create-commit` skill, suggesting the message `feat(<skill-name>): add <skill-name> skill`

### Updating a skill

1. Read the existing `SKILL.md` before making changes
2. Keep the `name` field in sync with the directory name; to change either, follow Renaming a skill
3. Bump the minor part of `metadata.version` (`1.8` → `1.9`) whenever agent behavior changes; leave it unchanged for typo or formatting fixes
4. When adding or changing a rule, state its reason alongside it. A reason written at the time of the change is cheap; one reconstructed later is often guessed.
5. If touching the `description`, check that the `Use when...` condition and any `TRIGGER when:` / `DO NOT TRIGGER when:` lines still match the skill's scope
6. Apply the `refine-prose` skill to any `description` or body text that is rewritten or newly authored before saving
7. Update any repository docs that list or describe skills, such as `AGENTS.md` or `README.md`, if they exist. If the repository keeps a `CHANGELOG.md`, add an entry naming the skill, its new version, and what changed and why.
8. Commit via the `create-commit` skill, suggesting `feat(<skill-name>):`, `fix(<skill-name>):`, or `docs(<skill-name>):` depending on the nature of the change, followed by a lowercase imperative description

### Renaming a skill

1. Move the directory: `git mv .agents/skills/<old>/ .agents/skills/<new>/`
2. Update the `name` frontmatter field to `<new>`
3. Search the repository for `<old>` (`grep -rn "<old>" .`) and update every reference in other skills, references files, `README.md`, and `AGENTS.md`. Other skills invoke each other by name, so a missed reference silently breaks composition.
4. Commit via the `create-commit` skill, suggesting `refactor(<new>): rename <old> to <new>`

### Deleting a skill

1. Confirm with the user before deleting
2. Remove the entire `.agents/skills/<skill-name>/` directory
3. Search the repository for `<skill-name>` and remove or update every reference, including other skills that invoke it, `README.md`, and `AGENTS.md`. A skill that names a deleted skill will try to invoke something that no longer exists.
4. Commit via the `create-commit` skill, suggesting `chore(<skill-name>): remove <skill-name> skill`

## Examples

**Creating a new skill called `deploy-staging`:**
> "Create a skill that deploys the app to staging using the deploy.sh script."

Expected: agent creates `.agents/skills/deploy-staging/SKILL.md` with frontmatter and instructions, and commits with `feat(deploy-staging): add deploy-staging skill`

**Updating an existing skill's description:**
> "Update the upsert-skill description to mention renaming."

Expected: agent reads the existing `SKILL.md`, updates the `description`, bumps `metadata.version`, and commits with `docs(upsert-skill): mention renaming in description`

**Deleting an obsolete skill:**
> "Remove the old `pdf` skill, we don't use it anymore."

Expected: agent confirms with the user, removes `.agents/skills/pdf/`, updates every reference to it, and commits with `chore(pdf): remove pdf skill`
