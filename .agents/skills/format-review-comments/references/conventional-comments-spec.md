# Conventional Comments — Specification

Source: [conventionalcomments.org](https://conventionalcomments.org/). This file follows the standard. The only addition is the rule on `praise` (see [Praise](#praise)), which is marked *(house)*.

## Format

```
<label> (decorations): <subject>

[discussion]
```

- **label** — the kind of comment (see [Labels](#labels))
- **decorations** — optional; in parentheses, comma-separated with no space after the comma, e.g. `(non-blocking)` or `(test,if-minor)`
- **subject** — the main message; keep it to one line
- **discussion** — optional; reasoning, context, and next steps, separated from the subject by a blank line. Link related issues or discussions here.

---

## Labels

The standard recommends the labels below. It also lets you depart from the list when that helps, but stick to it so that comments read the same across skills.

### `praise`
Highlights something positive. Never write false praise. Omitted by default in this repo *(house)*; see [Praise](#praise).

```
praise: elegant use of the iterator pattern here
```

### `nitpick`
A trivial request based on preference. Non-blocking by nature.

```
nitpick: variable name `tmp` could be more descriptive
```

### `suggestion`
Proposes an improvement. Say what to change and why it is better. A patch, or a `(blocking)` or `(non-blocking)` decoration, makes the intent clearer.

```
suggestion: consider caching this result — it's computed on every render

You could memoize with `useMemo` keyed on `userId`.
```

### `issue`
Points out a specific problem, whether users would see it or not. Pair it with a suggested fix, either in the discussion or as a separate `suggestion`. If you aren't sure a problem exists, write a `question` instead.

```
issue (blocking): this loop never terminates when `items` is empty

Guard with `if len(items) == 0 { return }` before the loop.
```

### `todo`
A small, trivial, but necessary change. The separate label tells the author it needs less thought than an `issue` or `suggestion`.

```
todo: remove this debug log before merging
```

### `question`
Raises a possible concern you aren't sure is relevant. Asking the author to clarify or look into it often settles it quickly.

```
question: is this intentionally case-sensitive, or should we normalise to lowercase first?
```

### `thought`
An idea that came up during the review. Non-blocking by nature. It can lead to follow-up work or mentoring.

```
thought: if we ever need to support multiple currencies, this will need to change — not a concern now
```

### `chore`
A simple task that must be done before the work can be accepted, usually part of a shared process such as updating a changelog or running a release check. Link to the process so the author knows how to complete it.

```
chore: add an entry to CHANGELOG.md — see "Changelog" in CONTRIBUTING.md
```

### `note`
Highlights something the reader should know. Always non-blocking.

```
note: this mirrors the pattern used in `auth/middleware.go` — keeping it consistent is intentional
```

### Optional expressive labels

The standard also offers these more specific labels. Use one only when it fits better than the core label it narrows.

| Label | Like | Use when |
|-------|------|----------|
| `typo` | `todo` | The problem is a misspelling |
| `polish` | `suggestion` | Nothing is wrong, but the quality can be improved right away |
| `quibble` | `nitpick` | Interchangeable with `nitpick` |

```
typo: s/recieve/receive/
```

---

## Decorations

The standard defines three decorations:

| Decoration | Meaning |
|------------|---------|
| `blocking` | Should prevent the work from being accepted until resolved |
| `non-blocking` | Should not prevent the work from being accepted |
| `if-minor` | The author should resolve it only if the change turns out to be minor or trivial |

### Blocking status

The standard sets no default blocking status for any label except `nitpick`, `thought`, and `note`, which are always non-blocking. Each team decides its own default, so readers can't infer the status from the label alone. When it matters whether a comment must be resolved before the work is accepted, say so with `(blocking)` or `(non-blocking)`. This applies especially to `issue`, `suggestion`, `todo`, and `chore`.

### Topic decorations

The standard lets you add topic decorations, such as `(security)`, `(test)`, or `(ux)`, as long as the set stays small and unambiguous. Too many decorations on one comment make it harder to read. Add one only when it changes how the reader should treat the comment, for example to flag a security risk for extra scrutiny.

### Combining decorations

```
suggestion (test,if-minor): add a case for an empty input
```

```
issue (security,blocking): user input is interpolated directly into the SQL query

Use a parameterised query instead.
```

Don't combine decorations that cancel each other out, such as `blocking` with `non-blocking`. `non-blocking` with `if-minor` also says nothing more than `non-blocking` alone.

---

## Praise

*(House rule.)* The standard encourages at least one `praise` per review. Skills in this repo leave it out by default: their output is read by agents and busy reviewers, and praise uses up their attention without asking for any action. Write `praise` only when the user or the calling skill asks for it. When you do, keep it sincere and specific.

---

## Tips

- Keep the subject to one line; put the detail in the discussion.
- Always label a comment. A comment without a label is ambiguous.
- If you aren't sure a problem exists, ask a `question` rather than raise an `issue`.
