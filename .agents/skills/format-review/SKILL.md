---
name: format-review
description: >
  Formats review feedback on code, pull requests, plans, skills, or documents
  using the Conventional Comments standard (label (decorations): subject).
  Apply whenever producing review findings, including as a step inside another
  review skill. Invoke directly when the user asks to format feedback, use
  conventional comments style, or label a comment as blocking, suggestion, or
  nitpick. Also holds the shared rules for a review's summary and its
  recommended next steps, which apply only when the calling skill or the user
  asks for them.
  DO NOT TRIGGER when: the user asks for a review that another review skill
  covers, such as review-pr or review-plan (use that skill, which calls this
  one); giving a plain verdict such as "should we ship this?"; or writing or
  polishing your own text such as a commit message or PR description (use
  refine-prose for polishing).
license: Apache-2.0
metadata:
  author: geemus
  version: "1.9"
---

# Format Review

Formats review comments using the [Conventional Comments](https://conventionalcomments.org/) standard. A label tells the reader at once whether a comment must be resolved, is optional, or is only for information.

It also defines how to write a review's [summary](#summary) and [recommendation](#recommendation), so every review skill ends the same way. Formatting is the default: write a summary or recommendation only when the calling skill or the user asks for that part. Reformatted comments and reports with their own ending don't need either.

## When to apply

Apply this format to review findings: comments on code, a pull request, a plan, a skill, an agent instruction file, or a document. That includes findings written while running another review skill, so the caller doesn't need to ask for it. The list is illustrative; the test is whether you are giving the author feedback they may act on.

Don't apply it when the output isn't a set of findings. A labeled comment implies a review, so the label would add noise. Examples (illustrative):
- A one-line verdict the user asked for, such as "should we ship this?". Answer it in plain prose.
- Text you are writing or rewriting yourself, such as a commit message, a PR description, or prose being polished.

## Steps

### Writing new findings

Use these steps when reviewing, whether invoked directly or as a step in another skill:

1. If you're unsure which label fits, or want `typo`, `polish`, or `quibble`, read `references/conventional-comments-spec.md` for per-label examples.
2. For each finding, choose the label that matches its intent (see [Choosing a label](#choosing-a-label)).
3. Add decorations only as [Choosing decorations](#choosing-decorations) describes.
4. Write the comment in the format below. Put the fix, if you have one, in the discussion.
5. Leave out `praise` unless the user or the calling skill asks for it (see [Praise](#praise)).

### Formatting existing comments

Use these steps when the user gives you comments to reformat:

1. Identify the comments to format, from the user's message or context. If you can't tell which text to format, ask.
2. For each comment, choose a label and decorations as described below, keeping the comment's meaning. Don't add a fix or a blocking status the original doesn't state: the comments are someone else's, and deciding how severe they are is that person's call. If it's unclear whether a comment must be resolved, ask. Keep any `praise` the user wrote; leaving it out by default applies only to new findings.
3. Output the reformatted comments in the same order as the originals.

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
- **Sure of the problem, but the fix depends on a choice only the author can make:** use `question`, name the options, and recommend one with its reason. Without a recommendation the author usually has to come back and ask for one; with it, they can accept it in a word or pick another. Leave it out only when you have no basis to prefer an option, and say so. If part of the fix is settled, split it: an `issue` or `todo` for that part, and a `question` for the choice. A finding that needs the author's decision should look like one.
- **Unsure whether to use `note` or `thought`:** use `note`, because it tells the reader plainly that they can skip it.

## Choosing decorations

The standard sets no default blocking status for most labels. This skill sets one: a comment without `(blocking)` is non-blocking. Readers then only have to look for one word to know what must be resolved, and comments that don't block need no decoration.

- Add `(blocking)` to any label when accepting the work with the comment unresolved would cause real harm, such as a security hole, data loss, incorrect behavior, or breaking callers. Decide by consequence, not by label: a `question` about a possible injection path can block, and an `issue` about a misleading log message usually doesn't. A serious problem that existed before the change, or lies outside its scope, usually belongs in a follow-up rather than blocking this work. Calling skills may define what counts as harm for their kind of review.
- Add `(non-blocking)` only for emphasis, on an `issue` or `todo` a reader might otherwise assume blocks.
- Add `(if-minor)` when the change is worth making only if it turns out to be small.
- Add a topic decoration, such as `(security)` or `(test)`, only when it changes how the reader should treat the comment.
- Always mark a `chore` `(blocking)`: it is required before acceptance by definition, and the decoration keeps it visible to a reader scanning for `(blocking)`.
- Leave out decorations on `nitpick`, `thought`, and `note`, which are always non-blocking.

Use as few decorations as you can: each one should tell the reader something the label doesn't.

## Praise

The standard encourages praise. This skill leaves it out by default: review output is read by agents and busy reviewers, and praise uses up their attention without asking for any action. Write `praise` only when the user or the calling skill asks for it.

## Summary

Apply this section only when asked for a summary. After the findings, write 3–7 sentences as a single `note`, covering:

- The overall assessment, using the calling skill's scale if it gives one
- The most important finding, naming any blocking issues
- Any pattern across the findings
- Any checks or dimensions skipped, including by a review skill the caller ran, and why
- Anything else the calling skill lists

## Recommendation

Apply this section only when asked for a recommendation. After the summary, say what to do with the findings, so the user can answer with a word instead of working out a plan from the list. Refer to findings by letter and cover each one that asks for something; a `note` or `thought` needs no action. Leave out a group with no findings:

- **Apply**: worth fixing, and the fix is clear.
- **Decide first**: the fix depends on a choice only the user can make. Put every `question` here, since it needs an answer before anyone can act on it. Say what the choice is and which option you'd pick.
- **Skip**: the fix costs more than the problem, for example because the case is unlikely. Say why.

End by offering to apply the findings you recommend, in the way the calling skill names, if there is one, and change nothing until the user chooses. If no finding asks for action, say no changes are needed and offer nothing. If nobody can answer, give the recommendation and apply nothing.

## Examples

```
a. suggestion: consider extracting this into a helper so it can be reused

b. issue (blocking): this will panic on nil input; add a nil check before dereferencing

c. question: why is this sorted descending? just want to make sure it's intentional

d. typo: s/recieve/receive/
```

**A blocking question:**

```
question (blocking): can `path` reach this handler without passing through `sanitize`? If so, this is a path traversal.
```

**Splitting a settled fix from the author's choice:**

```
a. issue (blocking): the retry loop has no upper bound

b. question: should it give up after a fixed count, or after a time budget? I'd use a fixed count of 5: callers already retry on failure, so a short, predictable bound is enough.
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
a. issue: this will crash on empty lists

b. nitpick: the variable name is confusing
```
