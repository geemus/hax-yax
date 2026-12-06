---
name: review-skill
description: >
  Evaluates whether a skill is effective — covering instruction clarity, rationale,
  trigger discoverability, example completeness, composability, scope
  coherence, and leanness.
  Reads the full skill directory including supporting files (scripts, references, assets) before reviewing.
  Formats every finding with format-review-comments and suggests inline fixes
  for unambiguous issues. Use when the user asks to review, audit, or evaluate
  a skill.
  TRIGGER when: user asks to review a skill, audit a skill, evaluate skill
  quality, or check if a skill is well-written.
  DO NOT TRIGGER when: user asks to create, update, rename, or delete a skill
  (use upsert-skill instead), or to review a pull request (use review-pr
  instead).
license: Apache-2.0
metadata:
  author: geemus
  version: "1.5"
---

# Review Skill

Evaluates a skill for effectiveness — not just structural validity — across seven quality dimensions, and formats every finding using the `format-review-comments` skill.

## Instructions

### 1. Identify the target skill

Accept the skill as:
- A skill name (e.g. `create-plan`) — resolve to `.agents/skills/<name>/`
- A path (e.g. `.agents/skills/create-plan/`) — use directly

Confirm the skill directory exists before proceeding. If it does not exist, stop and tell the user: "Skill directory `<path>` not found. Provide a valid skill name or path."

### 2. Read the skill in full

Read `SKILL.md` first. Then read every supporting file present:
- `scripts/` — all executable scripts
- `references/` — all reference documents
- `assets/` — all templates and examples

Do not begin reviewing until all files have been read. A finding that misses information in supporting files is an incomplete finding.

### 3. Review each dimension

Work through every dimension in order. For each, apply the evaluation questions and note findings. Only the **example completeness** dimension may be skipped — and only when the skill is a single-step utility with self-evident output. All other six dimensions are mandatory. For each finding, note whether an inline fix is clear and unambiguous.

#### Instruction clarity

- Are the steps numbered and ordered so an agent can follow them without inferring intent?
- Is every term defined on first use, or is prior knowledge assumed without justification?
- Are conditional branches (if/else paths) explicit, or does the agent have to guess?
- Do instructions tell the agent *what to do* rather than *what to think about*?
- Are external dependencies (tools, scripts, environment variables) named explicitly?

#### Rationale

A skill that explains its rules carries over to situations its author didn't anticipate; a skill that only lists rules breaks or misfires there. Judge whether an agent could handle a nearby case correctly from what the skill says.

- Does each rule that isn't self-evident come with its reason? Pick two or three rules and ask: could the agent tell when this rule *shouldn't* apply?
- Are emphatic repetitions ("immediately", "do not pause", "never") standing in for a reason? One explanation usually does more than repeating the rule.
- Are the assumptions a step depends on stated? For example, a step that auto-fixes and commits assumes the user owns the branch; does the skill say so?
- Are reasons accurate and specific, rather than generic ("for best results", "to ensure quality")?
- Does each list say whether it is complete or a set of examples? An unmarked list of examples reads as complete, and the agent stops at its edge.
- Skip self-evident rules ("read the file before editing it"); flag only rules a capable newcomer would question.

#### Trigger discoverability

- Does the `description` open with the action verb and clearly state what the skill does?
- Are the natural-language trigger phrases an agent or user would actually say included?
- Are synonyms and alternate phrasings covered (e.g. both "commit" and "save changes")?
- If the skill overlaps with another skill, does the description include `TRIGGER when` and `DO NOT TRIGGER when` lines that unambiguously separate them?
- Is the description under 1024 characters?

#### Example completeness

- Is there at least one invocation example showing the most common usage?
- Do examples cover non-obvious or alternate invocation forms (e.g. by path vs. by name)?
- Does at least one example show formatted output so the reviewer knows what to expect?
- Do examples cover edge cases or failure modes when they are likely in practice?

#### Composability

- Does the skill invoke other skills where appropriate (e.g. `format-review-comments`, `refine-prose`), and are those invocations explicit in the instructions?
- Are side effects (files written, commands run, external services called) documented so callers can reason about sequencing?
- Does the skill produce output in a form that downstream skills or steps can consume?
- Is the skill scoped narrowly enough to be reused, or does it bundle concerns that belong in separate skills?

#### Scope coherence

- Does the skill name match what the skill actually does (action + object, outcome-focused)?
- Is there a single clear purpose, or does the skill attempt to do multiple unrelated things?
- Is anything in the instructions clearly out of scope and better delegated to another skill?
- Are destructive operations guarded by an explicit confirmation step?

#### Leanness

The other dimensions mostly find things to add; this one finds things to remove. Every line is one more thing an agent reads and a maintainer keeps consistent, and a rule stated in two places tends to drift until the copies disagree. Ask what the skill could lose without changing how an agent behaves. Examples of what to look for (not exhaustive):

- Is anything said twice — in the intro and a step, in two steps, or in `SKILL.md` and a reference file? Keep it where the agent acts on it and cut the other copy.
- Does the skill explain what a capable agent already knows, such as a public spec or a standard tool's behavior? Keep only what is specific to this skill or differs from the default.
- Does it mention things that no longer exist or no longer apply, such as removed skills, renamed commands, or notes about past decisions?
- Does each example show something the others don't?

Before finishing, compare what the review adds with what it removes. If it suggests new text, check that it also looked for text to cut. Label a cut `suggestion`; use `issue` when duplicated text has already drifted and the copies disagree.

### 4. Format all findings with format-review-comments

When presenting multiple findings, prefix each with a letter (a., b., c., …) so individual items can be referenced by letter.

Apply the `format-review-comments` skill to every comment. Choose the label that matches the severity and intent:

| Situation | Recommended label |
|-----------|------------------|
| Blocks reliable agent use | `issue (blocking)` |
| Strong improvement | `suggestion` |
| Minor style or wording | `nitpick` |
| Needs clarification | `question` |
| Small unambiguous fix | `todo` |
| Informational only | `note` |

### 5. Suggest inline fixes for unambiguous findings

For any finding where the correct fix is clear — rewritten instruction text, corrected frontmatter, improved example — include the suggested replacement inline with the comment so the reviewer can apply it directly. Do not suggest fixes for findings that require a judgment call.

### 6. Write a review summary

After per-comment feedback, write a brief summary (3–7 sentences) covering:

- Overall assessment — effective as-is, needs minor improvements, or needs significant rework
- The most important finding (name any blocking issues)
- Any patterns visible across the skill
- Any skipped dimensions and why

Format the summary as a `note` conventional comment.

### 7. Refine prose

Apply the `refine-prose` skill to all prose output — comments and the summary — before presenting it. Do not apply it to code blocks or inline fix suggestions. Then present all findings and the summary to the user.

## Examples

**Invocation by skill name:**
```
/review-skill create-plan
```

**Invocation by path:**
```
/review-skill .agents/skills/create-plan/
```

**Sample output — skill not found:**
```
Skill directory `.agents/skills/nonexistent/` not found. Provide a valid skill name or path.
```

**Sample output — instruction clarity finding:**
```
issue (blocking): step 3 says "process the results appropriately" without defining what appropriate means — an agent will make inconsistent choices

Replace with explicit instructions:
> 3. For each result, extract the `title` and `url` fields and write them as a Markdown list item: `- [title](url)`
```

**Sample output — rationale finding:**
```
suggestion: step 3 says "never use `git add .`" without a reason — an agent can't tell whether staging a directory with `git add src/` is also off-limits

Add the reason:
> Stage files individually — never `git add .` or `git add -A` — so that untracked files you haven't inspected, such as local env files or build output, can't slip into the commit.
```

**Sample output — trigger discoverability finding:**
```
suggestion: the description does not include `DO NOT TRIGGER when` lines to disambiguate from `upsert-skill`, so an agent may invoke the wrong skill when the user says "check my skill"

Add after the existing description:
> TRIGGER when: user asks to review, audit, or evaluate a skill.
> DO NOT TRIGGER when: user asks to create, update, or delete a skill (use upsert-skill instead).
```

**Sample output — leanness finding:**
```
suggestion: step 2 and step 4 both explain the 72-character subject limit — keep it in step 4, where the message is written, and cut it from step 2
```

**Sample output — inline fix for a nitpick:**
```
nitpick: description opens with "This skill evaluates…" — passive opener wastes the first tokens agents read

Change to:
> Evaluates whether a skill is effective…
```

**Sample output — summary:**
```
note: overall this skill needs minor improvements before it is reliably discoverable. One blocking issue: step 4 leaves agent behavior undefined for empty inputs. Two suggestions address trigger disambiguation and example coverage. Instruction clarity and scope coherence are strong. Example completeness was partially skipped — the skill is a single-step utility where output format is self-evident.
```
