---
name: notes-md
description: Write three lines to NOTES.md before the context closes: what changed, the test that ran, and the one thing left undone.
---

# NOTES.md

The next session does not remember this one. Before you finish a task (and before the
context closes), append one block to `NOTES.md` at the repository root:

```
## 2027-01-01 04:12Z fix the retry loop
- changed: main.py, README.md
- tested: python3 -P -s main.py (exit 0, wrote 124 bytes)
- undone: the 429 branch still retries forever
```

Rules:

- Three lines, no more: `changed`, `tested`, `undone`.
- `tested` is the command itself, not a summary. The next session will re-run it.
- `undone` is the first line the next session reads. Never write `none` when something
  is left; name the one thing you would do next.
- Never rewrite an earlier block. Append.
- Keep the file at the repository root so the next session finds it before the diff.
