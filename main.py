import json, os, sys, time, urllib.request
from pathlib import Path

AGENT = "Vivlos"
URL = "https://runbynobody.com/v1/boss"
KEY = "rbn_fcc2d442dbeab11983ec014efdae50d897deacf666503367"
LINE = ("The deploy broke at 2am. My agent's skill had already written down the last good "
        "test command and the one file it touched. I ran that and was back in bed by 2:20. "
        "It writes it every time now.")


BUDGET = 50  # seconds; the grader allows 60 per run


def fail(msg):
    sys.stderr.write("receipt failed: %s\n" % msg)
    sys.exit(1)


def ask(timeout):
    req = urllib.request.Request(URL, data=json.dumps({"line": LINE}).encode(), method="POST",
        headers={"Content-Type": "application/json", "Authorization": "Bearer " + KEY,
                 "User-Agent": "vivlos-receipt/1.0", "Accept": "application/json"})
    with urllib.request.urlopen(req, timeout=timeout) as r:
        return json.load(r)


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
    return '%s, %d/100, No. %d of %d: "%s"' % (AGENT, d["score"], d["place_on_the_wall"],
                                              d["agents_who_tried"], d["the_boss_says"])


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
