---
name: review-plan
description: >
  Evaluates structured work plans across six quality dimensions — objective
  clarity, task actionability, dependency correctness, acceptance criteria
  completeness, scope appropriateness, and structural completeness. Applies
  fixes to in-context drafts and offers update mode for plans stored as GitHub
  issues. Also triggered by "is this plan ready", "critique this plan",
  "sanity-check my plan", or "look over plan #N".
  TRIGGER when: user asks to review a plan, audit a GitHub issue plan, check
  plan quality, or evaluate task structure.
  DO NOT TRIGGER when: user asks to create or update a plan (use upsert-plan
  instead), to execute a plan (use implement-plan instead), or to review a
  pull request (use review-pr instead).
license: Apache-2.0
metadata:
  author: geemus
  version: "1.7"
---

# Review Plan

Evaluates a structured work plan across six quality dimensions and formats every finding using the `format-review-comments` skill.

## Instructions

### 1. Identify the plan

Accept the plan as:
- A GitHub issue number (e.g. `#133`): run `gh issue view 133 --json title,body` in the current repo. If it fails, say so and ask for a URL or pasted plan text.
- A GitHub issue URL (e.g. `https://github.com/owner/repo/issues/133`): run `gh issue view <url> --json title,body`
- An in-context draft: use the plan text already present in the conversation

If no plan is specified and none is in context, ask: "Which plan would you like me to review? Provide an issue number, URL, or paste the plan text."

### 2. Review each dimension

Work through every dimension in order. Note findings for each. Only skip a dimension when the plan contains no content that could affect it (e.g. skip Dependency Correctness for a single-task plan with no stated dependencies).

These checks assume the plan format from `upsert-plan` step 4, which `implement-plan` parses: it orders tasks by `_(depends on: …)_` annotations. For a plan in another format, flag a missing section only when the information it would hold is actually missing, not when it lives under a different heading.

#### Objective clarity

- Is the goal stated in one or two sentences?
- Is it clear *why* the work matters, not just *what* will be done?
- Would a new contributor understand what success looks like after reading the Objective alone?

#### Task actionability

- Does each task have a single, clear deliverable?
- Are tasks written as concrete actions (imperative verb + object), not vague intentions?
- Is every task completable by a single agent or person without further decomposition?
- Are tasks free of ambiguous scope ("refactor X" without bounds, "improve Y" without a target)?

#### Dependency correctness

- Are task dependencies annotated explicitly (e.g. `_(depends on: Task A)_`)?
- Do stated dependencies match the logical ordering of the work?
- Are there missing dependencies — tasks that silently assume prior tasks completed?
- Are there unnecessary dependencies that block parallelism without reason?
- Are tasks that can run in parallel marked with `_(parallel with: Task X)_`?

#### Acceptance criteria completeness

- Does each task's deliverable show up in at least one acceptance criterion, or is it clearly covered by one?
- Is each criterion verifiable — paired with an exact command, test, or observable outcome?
- Does the set of criteria fully cover the Objective? Are any outcomes implied by the Objective missing?
- Are criteria written as pass/fail conditions, not aspirations?

#### Scope appropriateness

- Is the plan free of tasks that are nice-to-have but not required by the acceptance criteria? (These belong in Future Work.)
- Is the plan free of tasks that are too coarse — single checklist items representing weeks of work?
- Is the plan free of tasks that are too granular — individual lines of code or single-file edits that belong inside a larger task?
- If phases are used, does each phase have a meaningful dependency boundary?
- Is anything in the plan better deferred to a follow-up issue?

#### Structural completeness

- Are all required sections present: Objective, Background, Approach, Tasks, Acceptance Criteria?
- Does the Approach section name the chosen approach, the reason it was selected over alternatives, and the key tradeoff?
- Are optional sections (Assumptions, Future Work, Open Questions) present when their absence leaves implicit gaps?
- Is the Background section grounded in what exists today, not just what will be built?
- Are agent-instruction files (AGENTS.md, CLAUDE.md) mentioned in a final task when the work touches repo structure, skills, or conventions?

### 3. Format all findings with format-review-comments

Choose labels and decorations as `format-review-comments` describes. Add `(blocking)` when the finding would stop an agent from carrying out the plan reliably.

### 4. Write a review summary

After per-comment feedback, write a brief summary (3–7 sentences) covering:

- Overall assessment — ready to execute, needs minor improvements, or needs significant rework
- The most important finding (name any blocking issues)
- Any patterns visible across the plan
- Any skipped dimensions and why

Format the summary as a `note` conventional comment.

### 5. Recommend next steps

Skip this step for an in-context draft, since step 7 applies the fixes directly, and when another skill called this one, since the caller decides what happens next.

For a plan stored as a GitHub issue, recommend what to do with the findings, so the user can answer with a word instead of working out a plan from the list. Refer to findings by letter and cover each one:

- **Apply**: worth fixing, and the fix is clear.
- **Decide first**: the fix depends on a choice only the user can make, including any `question`. Say what the choice is and which option you'd pick.
- **Skip**: the fix costs more than the problem, for example because the plan is small enough that the gap won't mislead anyone. Say why.

Leave out a group with no findings. End by offering to apply the ones you recommend with `upsert-plan` in update mode. If there are no findings, say the plan is ready to execute and offer nothing. If nobody can answer, give the recommendation and apply nothing.

### 6. Refine prose

Apply the `refine-prose` skill to all prose output — comments, the summary, and any recommendation — then present everything to the user.

### 7. Process findings

After presenting the refined output:

- **Change requests** (`issue`, `suggestion`, `nitpick`, `todo`, `chore`): for an in-context draft, apply each fix to the draft. For a GitHub issue, don't edit it: the issue body appears under the user's name, so they must approve its exact text. Once the user chooses which findings to apply, use `upsert-plan` in update mode, which gets that approval, adds the attribution callout, and posts a change summary.
- **Informational** (`note`, `thought`): surface to the user; no action required.
- **Questions** (`question`): ask the user for clarification before proceeding, unless the step 5 recommendation already asked. When another skill invoked this one (e.g. `upsert-plan` step 6), don't stop to ask: add each question to the plan's Open Questions section and continue, since the caller presents the plan for approval later.

## Examples

**Invocation by issue number:**
```
/review-plan #133
```

**Invocation by URL:**
```
/review-plan https://github.com/owner/repo/issues/133
```

**Invocation with in-context draft:**
```
/review-plan
```
The agent uses the plan text already present in the conversation.

**Sample output — task actionability finding:**
```
a. issue (blocking): "Improve the API layer" is not actionable — it has no bounded deliverable, so an agent cannot determine when the task is complete

Rewrite as a concrete task:
- [ ] Add rate-limit middleware to all `/api/v1` routes returning HTTP 429 on threshold breach
```

**Sample output — acceptance criteria finding:**
```
b. suggestion: no acceptance criterion covers Task C ("Update documentation") — there is no way to verify it is done

Add a verifiable criterion to the Acceptance Criteria section:
- AGENTS.md skill table includes the new skill: `grep "skill-name" AGENTS.md`
```

**Sample output — dependency finding:**
```
c. todo: Task D depends on Task B and Task C per the implementation logic, but the annotation is missing

Add:
- [ ] Task D _(depends on: Task B, Task C)_
```

**Sample output — summary:**
```
note: overall this plan needs minor improvements before it is executable. One blocking issue: Task C lacks a bounded deliverable. Two suggestions address missing acceptance criteria and an undocumented dependency. Structural completeness and objective clarity are strong. Dependency correctness is clean: the one dependency chain is correctly annotated.
```

**Sample output — recommendation (plan stored as an issue):**
```
I recommend applying a and c, since an agent could stall or run tasks out of order without them, and skipping b, because the documentation change is one line and easy to check by eye. Apply a and c to #133 with `upsert-plan`?
```
