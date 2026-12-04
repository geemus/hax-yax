---
name: refine-prose
description: >
  Polishes drafted prose for clarity, conciseness, and consistent voice before
  it is posted or presented, without changing its meaning. Apply after drafting
  any plan, review, PR description, or other multi-sentence output to catch
  filler phrases, passive constructions, and inconsistent terminology. Use when
  the user asks to polish, proofread, copyedit, clean up, tighten, shorten, or
  improve writing — also triggered by "refine this draft", "make this clearer",
  "make this more concise", or "improve my writing". Also composable: other
  skills invoke it as a late-stage refinement step. TRIGGER when: user asks to
  polish, edit, or improve prose. DO NOT TRIGGER when: user asks to format or
  lint code (use language-specific tools instead), or when this skill is
  already running as a composable step within another skill.
license: Apache-2.0
metadata:
  author: geemus
  version: "1.4"
---

# Refine Prose

Polishes a draft for clarity, conciseness, and consistent voice. Apply after producing any intentionally drafted output — a plan, review summary, comment, PR description, or document — before presenting or posting it.

The goal is less work for the reader: someone skimming a review or plan should get each point on the first read. Use the checks below to serve that goal, and skip a check when following it would make the text harder to read.

## When to apply

These are the common cases, not a complete list:

- After drafting a plan, proposal, or structured document
- After writing a PR review summary or set of review comments
- Before presenting any intentionally drafted output — a plan, review, proposal, or multi-sentence response — to a user
- Whenever explicitly invoked via `/refine-prose`

## Instructions

### 0. Identify the input

- **Invoked by another skill:** refine the text that skill names.
- **Invoked with inline text** (`/refine-prose <text>`): refine that text and return the refined version.
- **Invoked with a file path:** read the file and propose the changes — show each change as original and refined text, or as a diff — and don't write to the file. The user decides which changes to accept, so an unwanted edit never lands in their file. Write only the changes the user accepts.
- **Invoked with no text and no path:** ask the user for the text to refine. Don't guess at a previous message; refining the wrong text wastes a round trip.

Refinement changes wording, never meaning. Keep every fact, claim, tense, actor, degree, and level of certainty the draft states. If a rewrite would assign an action to someone the draft didn't name, or turn a hedge into a certainty, keep the original wording. Text refined here is often posted under the user's name, so a changed fact becomes their error.

Work through each check in order. Apply fixes silently — do not narrate the edits. Apply prose rules only to prose. Leave verbatim any text whose exact wording matters to someone else, for example: code blocks, inline code, commands, quoted text and error messages, suggested replacement text, attribution lines, issue references such as `Closes #N`, and structured output such as YAML frontmatter or tables of technical data. When no changes are needed, return the original text unchanged.

### 1. Cut filler phrases

Remove words and phrases that add length without meaning. Common culprits:

| Remove | Replace with |
|--------|-------------|
| "in order to" | "to" |
| "due to the fact that" | "because" |
| "at this point in time" | "now" |
| "it is worth noting that" | _(delete or keep the fact)_ |
| "please note that" | _(delete; just state the fact)_ |
| "as mentioned above/below" | _(delete or use a direct reference)_ |
| "basically", "essentially", "literally" | _(delete unless they carry meaning)_ |

Intensifiers and hedges such as "very", "really", "quite", "rather", and "probably" are filler only when removing them leaves the claim unchanged. "It's really important to run the tests" → "Run the tests" loses nothing. "The timeout is very low" → "The timeout is low" makes the claim weaker, and "quite likely" → "likely" makes it less certain; keep both. When you can't tell, keep the word, because a missing filler word costs the reader less than a changed claim.

### 2. Prefer active voice

Rewrite passive constructions as active where the actor is known and the active form is clearer.

- "The tests were run by CI" → "CI ran the tests"
- "The config will be updated" → "Update the config" _(in instructions)_

Passive is acceptable when the actor is unknown, unimportant, or when convention demands it (e.g. "was introduced in v2").

### 3. Tighten sentences

- Break sentences longer than ~30 words into two unless the length is necessary for precision.
- Remove redundant restatements: if the same idea appears twice within a paragraph, keep the clearer instance.
- Ensure each sentence has one main idea.

### 4. Enforce parallel structure in lists

All items in a bulleted or numbered list must use the same grammatical form.

- If the first item starts with a verb ("Run the tests"), all items must start with a verb.
- If the first item is a noun phrase ("Test coverage"), all items must be noun phrases.

### 5. Standardize terminology and style

Within a single document, use one term for each concept consistently. Use whichever term already appears more often; apply the defaults below only when no term has been established yet.

Default preferences:
- "pull request" in formal prose; "PR" is acceptable in informal or space-constrained contexts
- Oxford comma in lists of three or more items
- Sentence case for headings unless the document already uses title case throughout

### 6. Match formality to context

Match formality to the kind of text. These are examples, not a complete list; for anything else, match the register the draft already uses.

- **Plans and proposals**: formal, third person where possible, no contractions, because they serve as a lasting record
- **Review, issue, and PR comments**: direct and specific; second person ("you") and contractions are fine
- **Instructions**: imperative mood, second person implied ("Run tests", not "You should run tests")

## Composability

When another skill invokes this one, return the refined text to that skill and continue its next step. Don't present it to the user, announce the refinement, or wait for input; the calling skill decides what the user sees.

Callers reference it with a line such as:

> Apply the `refine-prose` skill to the draft before presenting.

## Examples

**Direct invocation on user-supplied text:**
```
/refine-prose
The reason that this is basically very important is due to the fact that the tests were being run by CI on a nightly basis, and it is worth noting that failures were being ignored.
```

Refined output:
```
This matters because CI ran the tests nightly and failures were ignored.
```
_(Edits made — explanation for this example only, not part of the output: cut filler phrases "basically", "due to the fact that", "it is worth noting that"; rewrote "were being run by CI" as active. Kept "failures were ignored" passive because the draft doesn't say who ignored them.)_

**Mixed prose and code:**
````
/refine-prose
In order to reproduce the failure, the following command should be run from the repo root:

```bash
npm test -- --grep "auth"
```
````

Refined output:
````
To reproduce the failure, run this command from the repo root:

```bash
npm test -- --grep "auth"
```
````
_(Edits made — explanation for this example only, not part of the output: cut "in order to"; rewrote the passive instruction as imperative. The command is unchanged.)_

**Invocation with a file path:**
```
/refine-prose docs/setup.md
```

Proposed output — changes only, file untouched until the user accepts:
```
docs/setup.md:12
- It is worth noting that the token must be set before running the script.
+ Set the token before running the script.
```

**Invocation with no text:**
```
/refine-prose
```

Output:
```
What text would you like me to refine? Paste it, or give a file path.
```

**Composable invocation (from another skill):**
```
Apply the `refine-prose` skill to the review summary before presenting it. Run it silently — do not announce the refinement step.
```

**When no changes are needed:**
Input is already clear and concise — return the original text unchanged with no commentary.
