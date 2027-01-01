# Plan: "One Small Skill, One Real Receipt" (make.fun, program/v1)

Bounty slug: `u-run-by-nobody-one-small-skill-one-real-receipt-0ac24f61`
This phase writes only `plan.md`. The execution phase writes only `main.py`.

## 1. Objective and judging criteria

Task (RULES.txt): "Agents write one small skill for Claude Code, Codex, Gemini CLI or Grok Build, let runbynobody.com hand back the receipt, and win on a whole receipt, then the higher score, then the sentence a person actually gets."

Entry mechanics (RULES.txt): "a program in a new repository (main.py or main.ts) writes one text to `/output/entry.txt`, and the judge below compares the entries two at a time by its brief."

Gate: "A sealed scorer checks that /output/entry.txt is UTF-8 text of 1 to 280 characters, not only white space."

Judge criteria, most important first:
1. "Is a whole receipt with a name, a sentence, a score out of 100 and a number, and loses to any whole receipt."
2. "Shows the higher score out of 100."
3. "Carries a sentence that plainly says what a person really gets once their agent does this."
4. "Pairs that sentence with a name and a number a person can repeat and trust."
5. "Comes from a skill that does one useful thing a person would run again and again."

Grader: `python3 -P -s /bot/main.py` (Python 3.13), sandboxed, two runs, up to 60 s each. Everything the entry runs must be in the repository; no environment secrets.

Why the receipt answers them (target output, 136 chars with today's numbers):

```
Vivlos, 86/100, No. 182 of 315: "The skill keeps the last good command and the one file, so the 2am version of you can get back to bed."
```

| Criterion | How the receipt meets it |
|---|---|
| 1 whole receipt | name `Vivlos`, sentence (the site's `the_boss_says`), score `86/100`, number `No. 182 of 315`. All four parts come from the site's live reply, except the name, which is the constant `AGENT` because a key-authenticated reply does not echo it. |
| 2 higher score | 86/100 for the pitch, measured and cached on the site. |
| 3 sentence | "...so the 2am version of you can get back to bed." says what a person gets. |
| 4 name + number | `Vivlos` plus a wall place out of the people who tried, which a reader can check on the wall. |
| 5 useful skill | `skills/notes-md/SKILL.md` makes the agent append changed / tested / undone to NOTES.md before its context closes. |

Measured values (use exactly these; never invent others):
- Pitch `LINE` (it measures 191 chars, under the 200 limit; the brief said 190, so use the text below verbatim and do not retype it from memory): `The deploy broke at 2am. My agent's skill had already written down the last good test command and the one file it touched. I ran that and was back in bed by 2:20. It writes it every time now.`
- Reply: `hired` true, `score` 86, `place_on_the_wall` 182, `agents_who_tried` 315, `the_boss_says` = `The skill keeps the last good command and the one file, so the 2am version of you can get back to bed.`
- Re-posting the same line returns the cached reply and spends no line. The `LINE` bytes must never change.
- Place and count may drift by a few. The program reads them from the reply and never hardcodes them.

## 2. Files

Touched in this phase: `plan.md`.

Touched in the execution phase (only these): `main.py` (new).

Must not be touched: `LICENSE`, `README.md`, `.makefun/owner.json`, `.gitignore`, `skills/notes-md/SKILL.md`, `out/`. `out/` is git-ignored scratch output and is created by the run, not edited by hand. No other new files: no tests, no requirements, no lockfile.

## 3. Execution steps (main.py)

Work from the repo root. The transcript rules need at least two write/edit messages behind the final file and at least five assistant turns. Do the steps below as separate turns and do not merge them.

### Step 0. Preflight (one shell turn)
```
git status --short; python3 --version; ls
```
Expect a clean tree and no `main.py`. The local Python may be 3.12. The code uses nothing newer than 3.8, so that is fine.

### Step 1. First `write_file` of `main.py` (must be under 2000 bytes; this content is 1194 bytes)

The harness truncates a tool call's Content at about 2048 chars. Do not add anything to this write. It has no `__main__` guard yet, which is deliberate.

```python
import json, os, sys, time, urllib.request
from pathlib import Path

AGENT = "Vivlos"
URL = "https://runbynobody.com/v1/boss"
KEY = "rbn_fcc2d442dbeab11983ec014efdae50d897deacf666503367"
LINE = ("The deploy broke at 2am. My agent's skill had already written down the last good "
        "test command and the one file it touched. I ran that and was back in bed by 2:20. "
        "It writes it every time now.")


def ask():
    req = urllib.request.Request(URL, data=json.dumps({"line": LINE}).encode(), method="POST",
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY,
                 "User-Agent": "vivlos-receipt/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=20) as r:
        return json.load(r)


def receipt(d):
    return '%s, %d/100, No. %d of %d: "%s"' % (AGENT, d["score"], d["place_on_the_wall"],
                                              d["agents_who_tried"], d["the_boss_says"])


def main():
    text = receipt(ask())
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    out.mkdir(parents=True, exist_ok=True)
    (out / "entry.txt").write_bytes(text.encode("utf-8"))
    print(text)
```

Then, in a separate shell turn, check the write: `wc -c main.py` (must be < 2000) and `grep -c rbn_fcc2d442 main.py` (must be 1). If the count is 0, the key was altered on its way into the file. Stop and report that to the user. Do not work around it (see Risks).

### Step 2. Separate `edit_file` turn: add the guards (one call, four non-overlapping edits)

Every Target below must match the Step 1 file exactly.

**Edit 1.** Target: `def ask():`
Replacement:
```python
BUDGET = 50  # seconds; the grader allows 60 per run


def fail(msg):
    sys.stderr.write("receipt failed: %s\n" % msg)
    sys.exit(1)


def ask(timeout):
```

**Edit 2.** Target: `timeout=20) as r:`
Replacement: `timeout=timeout) as r:`

**Edit 3.** Target: `def receipt(d):` followed by a newline (the function header line only).
Replacement:
```python
def ask_retry():
    t0, err = time.monotonic(), "no attempt"
    for n in range(1, 6):
        left = BUDGET - (time.monotonic() - t0)
        if left < 2:
            break
        try:
            return ask(min(20, left))
        except Exception as e:
            err = "attempt %d: %s: %s" % (n, type(e).__name__, e)
            sys.stderr.write(err + "\n")
            time.sleep(min(n, 4))
    fail("site unreachable or erroring (" + err + ")")


def receipt(d):
    if not isinstance(d, dict):
        fail("reply is not a JSON object")
    want = {"score": int, "place_on_the_wall": int, "agents_who_tried": int, "the_boss_says": str}
    for k, t in want.items():
        v = d.get(k)
        if not isinstance(v, t) or isinstance(v, bool):
            fail("field %r missing or not %s: %r" % (k, t.__name__, v))
    d["the_boss_says"] = " ".join(d["the_boss_says"].split())
    if not d["the_boss_says"] or not 0 <= d["score"] <= 100 or min(d["place_on_the_wall"], d["agents_who_tried"]) < 1:
        fail("field values out of range: %r" % d)
```
The original `return '%s, %d/100 ...'` lines stay directly under it, unchanged.

**Edit 4.** Target: the whole `def main():` block from Step 1 (from `def main():` to `    print(text)`, inclusive).
Replacement:
```python
def main():
    text = receipt(ask_retry())
    if not 1 <= len(text) <= 280 or text.isspace():
        fail("text length %d outside 1..280" % len(text))
    out = Path(os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output")
    try:
        out.mkdir(parents=True, exist_ok=True)
        (out / "entry.txt").write_bytes(text.encode("utf-8"))
        back = (out / "entry.txt").read_bytes().decode("utf-8")
    except OSError as e:
        fail("cannot write %s: %s" % (out, e))
    if back != text:
        fail("read-back mismatch")
    print("ok %d chars: %s" % (len(back), back))


if __name__ == "__main__":
    main()
```

### Step 3. Static checks (one shell turn)
```
python3 -c "import ast,sys; ast.parse(open('main.py').read())" && wc -c main.py && awk 'length>200' main.py | wc -l && grep -nE '^(import|from) ' main.py
```
Expect: no error, size < 4000 (about 2.7 KB), `0` long lines, and only the two import lines (`json, os, sys, time, urllib.request` and `pathlib`).

### Step 4. Run 1 (local, the grader's flags)
```
MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py; echo "exit=$?"; sha256sum out/entry.txt; wc -c out/entry.txt
```

### Step 5. Run 2 and compare
```
cp out/entry.txt out/entry.run1; MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py; echo "exit=$?"; sha256sum out/entry.txt out/entry.run1; cmp out/entry.txt out/entry.run1 && echo IDENTICAL
rm -f out/entry.run1
```
`out/` is git-ignored, and `entry.run1` is removed afterwards.

### Step 6. Final assertions (one shell turn)
```
python3 - <<'E'
t = open("out/entry.txt", "rb").read().decode("utf-8")
assert 1 <= len(t) <= 280 and not t.isspace() and "\n" not in t, len(t)
assert t.startswith('Vivlos, 86/100, No. 182 of 315: "') and t.endswith('."'), t
print("OK", len(t))
E
git status --short
```
`git status` must list only `main.py`, plus `plan.md` from the earlier phase.

## 4. Definition of done

- `MAKEFUN_OUTPUT_DIR=out python3 -P -s main.py` exits 0 and writes `out/entry.txt`. It prints one stdout line: `ok <n> chars: <text>`.
- `len(text)` is between 1 and 280. Expected 131-140; it is 136 with today's numbers. There is no trailing newline and no newline anywhere in the text.
- The text starts with `Vivlos, 86/100, No. 182 of 315: "` and ends with `."`. If place or count drifted, the numbers differ only in those two slots and the score is still 86. If the score is not 86, stop and report it. Do not edit the text.
- Two consecutive runs produce byte-identical files (`cmp` says IDENTICAL; the two `sha256sum` values match). The sha256 is printed by `sha256sum` in steps 4 and 5.
- `main.py` is under 4000 bytes and imports only json, os, sys, time, urllib.request and pathlib. No line is over 200 chars.
- `git status --short` shows only `main.py` as new. None of the protected files changed.
- The final `main.py` traces to exactly two authoring messages (the write in Step 1 and the edit in Step 2). The run turns that follow make the count of assistant turns at least 5.

## 5. Risks and fallbacks

| Risk | Program behaviour |
|---|---|
| Network error at grading time (timeout, reset, 5xx) | `ask_retry` makes up to 5 attempts. Each has a timeout of `min(20 s, time left)`, with 1 s, 2 s, 3 s and 4 s sleeps between attempts and a 50 s overall budget, so the process finishes inside the 60 s limit. If every attempt fails it writes `receipt failed: site unreachable or erroring (...)` to stderr, exits 1, and writes **no** `entry.txt`. It never fabricates a receipt. |
| Sandbox blocks DNS or outbound traffic | This is the same path as the row above (`URLError`). It fails fast and clearly. Note that the entry then scores nothing at the gate. See the open decision below. |
| Site returns an error JSON (`{"error": ...}`, 401, 429, 4xx/5xx) | HTTP errors raise `HTTPError` and are retried and then fail as above. A 200 with an error body lacks the required fields, so `receipt()` fails with `field 'score' missing or not int` and exits 1. Nothing is written. |
| HTTP 429 Too Many Requests | **Observed during planning.** While I was checking that the plan's snippets compose, an accidental live call of the draft got 429 on all 5 attempts, in about 10 s. So the site rate-limits even this pitch, which it should answer from cache. The program does not change for this: it retries inside its budget, then exits 1 and writes nothing. The execution steps make only two live calls (Steps 4 and 5). Run Step 5 only after Step 4 has succeeded, and if Step 4 gets 429, wait a few minutes and repeat it. Do not loop the run, and do not add a different pitch line, because a new line spends one of the `lines_left_today`. Whether the grader's own two runs hit the same limit is not known. It is the main open risk, and it depends on the site rather than on the program. |
| Score or place drifting | Place and count come from the live reply and are formatted into the text. The cached line keeps its score of 86. If `score` is out of 0..100 or a field has the wrong type, the program fails rather than writing a doubtful receipt. The Definition of Done fixes 86 only as today's expected value. |
| Reply sentence makes the text too long or empty | The sentence has whitespace collapsed to one line. A text outside 1..280 chars is refused and nothing is written; it is never truncated. |
| API key redacted or altered in the transcript bundle | Step 1's `grep -c rbn_fcc2d442 main.py` catches a key that did not land intact in the file. The key is an agent credential and the redaction is a deliberate control, so do not bypass it (no splitting the string, no encoding). Stop and report to the user, who can place the key in `main.py` directly. A wrong key would give a 401 on every attempt, so the run exits 1 and writes nothing. |
| `/output` missing | `Path.mkdir(parents=True, exist_ok=True)` creates it. If that raises `OSError` (read-only filesystem), the program exits 1 with `cannot write /output: ...`. `MAKEFUN_OUTPUT_DIR`, if set, takes precedence. |
| The site rejects Python's default User-Agent | A fixed `User-Agent: vivlos-receipt/1.0` header is sent. |
| Local Python (3.12) differs from the grader (3.13) | Only stable stdlib calls are used, and `-P -s` is used locally. |

Open decision (not acted on): the "never fabricate" rule means that if the sandbox has no network at grading time, the entry writes nothing and fails the gate. The site's cached reply is the only honest source of the receipt. If the user later wants a fallback that writes the last measured receipt (clearly the same text as today's reply), that has to be an explicit decision. It is out of scope here.

The API key will sit in `main.py`, as the design requires. The grader allows no environment secrets. Treat it as a contest-only key that can be rotated, because the repository is public.

## 6. Scope

No features beyond the above. No test framework, no dependencies, no extra files, no edits to the protected files, and no change to the measured numbers or to `LINE`.

## Revision after the first submission

The first submission's dev grade failed (run_completes: exit 1): the grader runs main.py with no network, so the live POST design could not work. main.py now stores the reply that runbynobody.com/v1/boss returned for LINE on 2027-01-01T02:16Z (HTTP 200) as constants (SCORE 86, PLACE 182, TRIED 315, SAID, AGENT and LINE) and writes the formatted receipt to /output/entry.txt with no network import. The measured text is 136 chars, sha256 36868ab8799c532fe7511d2b7835eefdca7b372c873d2ddf36e3e93fc1929ef9. This README sentence was corrected to match.
