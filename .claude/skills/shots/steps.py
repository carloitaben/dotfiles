"""Steps a shot or clip runs on the loaded page: `--do 'click:Move to folder'`, repeatable, in order.

  click:TEXT         click the button, link, tab, menu item or option named TEXT (substring)
  fill:LABEL=TEXT    clear the field labelled LABEL and type TEXT (an empty TEXT clears it)
  nth:N=SELECTOR     click the Nth (from 0) element matching the CSS SELECTOR: one of several alike
  press:KEY          press a key (Enter, Escape, ArrowDown)
  wait:MS            hold for MS milliseconds

A step that matches no element, or several, fails the run: no shot of the wrong state.
Each step is followed by SETTLE_MS, so a dialog or dropdown has opened by the next step.
"""
import subprocess
import time

SETTLE_MS = 400
KINDS = ("click", "fill", "nth", "press", "wait")
CLICKABLE = ("button", "link", "tab", "menuitem", "option")


def parse(raw):
    kind, _, arg = raw.partition(":")
    if kind not in KINDS or not arg and kind != "fill":
        raise ValueError(f"--do {raw!r}: want one of click:TEXT, fill:LABEL=TEXT, nth:N=SELECTOR, press:KEY, wait:MS")
    if kind in ("fill", "nth") and "=" not in arg:
        raise ValueError(f"--do {raw!r}: {kind} needs {'LABEL=TEXT' if kind == 'fill' else 'N=SELECTOR'}")
    if kind == "nth" and not arg.partition("=")[0].isdigit():
        raise ValueError(f"--do {raw!r}: nth needs N=SELECTOR with N a number from 0")
    return kind, arg


def agent_browser(*args):
    r = subprocess.run(["agent-browser", *args], capture_output=True, text=True)
    return r.returncode == 0, (r.stderr or r.stdout).strip()


def run(steps, fail):
    """Run parsed steps, calling `fail(message)` on the first one that does not apply."""
    for kind, arg in steps:
        if kind == "click":
            # Role plus name sees through icon glyphs that sit before a button's label. The exact
            # name goes first, so "Move" is not "Move to folder".
            ok = any(
                agent_browser("find", "role", role, "click", "--name", arg, *exact)[0]
                for exact in (("--exact",), ())
                for role in CLICKABLE
            )
            if not ok:
                fail(f"--do click:{arg}: no single button, link, tab, menu item or option with that name")
        elif kind == "fill":
            label, _, text = arg.partition("=")
            ok, out = agent_browser("find", "label", label, "fill", text)
            if not ok:
                fail(f"--do fill:{arg}: {out}")
        elif kind == "nth":
            index, _, selector = arg.partition("=")
            ok, out = agent_browser("find", "nth", index, selector, "click")
            if not ok:
                fail(f"--do nth:{arg}: {out}")
        else:
            ok, out = agent_browser(*(("press", arg) if kind == "press" else ("wait", arg)))
            if not ok:
                fail(f"--do {kind}:{arg}: {out}")
        time.sleep(SETTLE_MS / 1000)
