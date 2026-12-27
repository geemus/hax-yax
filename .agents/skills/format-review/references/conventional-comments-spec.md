# Conventional Comments — Label and Decoration Reference

Source: [conventionalcomments.org](https://conventionalcomments.org/). `SKILL.md` holds the format and the rules for choosing labels, decorations, and blocking status; this file adds an example for each label and the standard's optional labels.

## Labels

The standard lets you depart from its recommended labels, but stick to them so that comments read the same across skills.

### `praise`
Highlights something positive. Never write false praise. Left out by default (see `SKILL.md`).

```
praise: elegant use of the iterator pattern here
```

### `nitpick`
A trivial request based on preference. Non-blocking by nature.

```
nitpick: variable name `tmp` could be more descriptive
```

### `suggestion`
Proposes an improvement. Say what to change and why it is better; a patch makes the intent clearer.

```
suggestion: consider caching this result — it's computed on every render

You could memoize with `useMemo` keyed on `userId`.
```

### `issue`
Points out a specific problem, whether users would see it or not. Pair it with a suggested fix, either in the discussion or as a separate `suggestion`.

```
issue (blocking): this loop never terminates when `items` is empty

Guard with `if len(items) == 0 { return }` before the loop.
```

### `todo`
A small, trivial, but necessary change. The separate label tells the author it needs less thought than an `issue` or `suggestion`.

```
todo (blocking): remove this debug log before merging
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
chore (blocking): add an entry to CHANGELOG.md — see "Changelog" in CONTRIBUTING.md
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

## Decorations

The standard defines three decorations:

| Decoration | Meaning |
|------------|---------|
| `blocking` | Should prevent the work from being accepted until resolved |
| `non-blocking` | Should not prevent the work from being accepted |
| `if-minor` | The author should resolve it only if the change turns out to be minor or trivial |

It also allows a small, unambiguous set of topic decorations, such as `(security)`, `(test)`, or `(ux)`.

Don't combine decorations that cancel each other out, such as `blocking` with `non-blocking`. `non-blocking` with `if-minor` also says nothing more than `non-blocking` alone.
