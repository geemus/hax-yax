---
name: format-review-comments
description: >
  Formats review feedback on code, pull requests, plans, skills, or documents
  using the Conventional Comments standard (label (decorations): subject).
  Apply whenever producing review findings, including as a step inside another
  review skill. Invoke directly when the user asks to format feedback, use
  conventional comments style, or label a comment as blocking, suggestion, or
  nitpick.
license: Apache-2.0
metadata:
  author: geemus
  version: "1.6"
---

# Conventional Comments

Formats review comments using the [Conventional Comments](https://conventionalcomments.org/) standard. A label tells the reader at once whether a comment must be resolved, is optional, or is only for information.

## When to apply

Apply this format to review findings: comments on code, a pull request, a plan, a skill, an agent instruction file, or a document. That includes findings written while running another review skill, so the caller doesn't need to ask for it. The list is illustrative; the test is whether you are giving the author feedback they may act on.

Don't apply it when the output isn't a set of findings. A labeled comment implies a review, so the label would add noise. Examples (illustrative):
- A one-line verdict the user asked for, such as "should we ship this?". Answer it in plain prose.
- Text you are writing or rewriting yourself, such as a commit message, a PR description, or prose being polished.

## Steps

### Writing new findings

Use these steps when reviewing, whether invoked directly or as a step in another skill:

1. Read `references/conventional-comments-spec.md` once per review, before writing the first comment. It defines each label and decoration. Labels such as `chore` and `todo` mean more specific things than their everyday sense.
2. For each finding, choose the label that matches its intent (see [Choosing a label](#choosing-a-label)).
3. Add decorations only as [Choosing decorations](#choosing-decorations) describes.
4. Write the comment in the format below. Put the fix, if you have one, in the discussion.
5. Leave out `praise` unless the user or the calling skill asks for it (see [Praise](#praise)).

### Formatting existing comments

Use these steps when the user gives you comments to reformat:

1. Identify the comments to format, from the user's message or context. If you can't tell which text to format, ask.
2. Read `references/conventional-comments-spec.md`.
3. For each comment, choose a label and decorations as described below, keeping the comment's meaning. Keep any `praise` the user wrote; leaving it out by default applies only to new findings.
4. Output the reformatted comments in the same order as the originals.

## Format

```
label (decorations): subject

[discussion]
```

- **label** — the kind of comment (see [Core labels](#core-labels))
- **decorations** — optional; in parentheses, comma-separated with no space after the comma, e.g. `(blocking)` or `(test,if-minor)`
- **subject** — a one-line summary; the main message
- **discussion** — optional; reasoning, a suggested fix, or a link to a related issue or discussion

When presenting several findings, prefix each with a letter (`a.`, `b.`, `c.`, …) so the reader can refer to one by letter.

## Core labels

| Label | Intent |
|-------|--------|
| `praise` | Highlights something positive; left out by default (see [Praise](#praise)) |
| `nitpick` | Trivial, preference-based request; always non-blocking |
| `suggestion` | Proposes an improvement; say what and why |
| `issue` | Points out a specific problem; pair it with a suggested fix |
| `todo` | Small, trivial, but necessary change |
| `question` | A possible concern you aren't sure is relevant |
| `thought` | An idea that came up while reviewing; always non-blocking |
| `chore` | A process task required before acceptance; link to the process |
| `note` | Something the reader should know; always non-blocking |

The standard also offers `typo`, `polish`, and `quibble` as narrower forms of `todo`, `suggestion`, and `nitpick`. See the reference for when to use them.

### Choosing a label

- **Unsure whether something is a problem:** use `question`. Asking costs the author less than defending code that turns out to be fine.
- **Sure of the problem:** use `issue`. Use `suggestion` when nothing is wrong but something could be better.
- **Sure of the problem, but the fix depends on a choice only the author can make:** use `question`, and name the options. If part of the fix is settled, split it: an `issue` or `todo` for that part, and a `question` for the choice. A finding that needs the author's decision should look like one.
- **Unsure whether to use `note` or `thought`:** use `note`, because it tells the reader plainly that they can skip it.

## Choosing decorations

The standard sets no default blocking status for `issue`, `suggestion`, `todo`, `question`, or `chore`. A reader can't tell from those labels alone whether a comment must be resolved, so:

- Add `(blocking)` when the comment must be resolved before the work is accepted.
- Add `(non-blocking)` to an `issue`, `todo`, or `chore` that can wait for a follow-up.
- Add `(if-minor)` when the change is worth making only if it turns out to be small.
- Add a topic decoration, such as `(security)` or `(test)`, only when it changes how the reader should treat the comment.
- Leave out decorations on `nitpick`, `thought`, and `note`, which are always non-blocking.

Use as few decorations as you can: each one should tell the reader something the label doesn't.

## Praise

The standard encourages praise. This repo leaves it out by default: review output is read by agents and busy reviewers, and praise uses up their attention without asking for any action. Write `praise` only when the user or the calling skill asks for it.

## Examples

```
suggestion: consider extracting this into a helper so it can be reused

issue (blocking): this will panic on nil input; add a nil check before dereferencing

question: why is this sorted descending? just want to make sure it's intentional

typo: s/recieve/receive/
```

**With multiple decorations:**

```
suggestion (test,if-minor): add a case for an empty input
```

**With a discussion containing a fix:**

````
issue (security,blocking): user input is interpolated directly into the SQL query

Use a parameterised query instead:

```python
cursor.execute("SELECT * FROM users WHERE id = %s", (user_id,))
```
````

**Formatting existing comments, before and after:**

Input:
> This will crash on empty lists.
> Also the variable name is confusing.

Output:
```
issue (blocking): this will crash on empty lists — add a guard before iterating

nitpick: variable name is unclear — consider renaming to reflect its purpose
```
