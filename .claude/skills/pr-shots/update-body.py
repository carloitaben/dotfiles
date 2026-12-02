#!/usr/bin/env python3
"""Read this session's shots manifest; fill a PR description's `## Proof` section.

An entry is a single `shot` (one image), a before/after `comparison` (two images), a `video`
(one video) or a `video-comparison` (before and after videos).

Layout of the `## Proof` section:
  `<stem>-desktop` + `<stem>-mobile` shots   one Desktop | Mobile table
  other single shots                         one image each, captioned
  comparison                                 a Before | After table
  video                                      one captioned video, a bare URL GitHub plays inline
  video-comparison                           a Before | After table of the two videos
Images carry a `width` far above the description's width. GitHub sizes a table to its content,
so widths that overflow make it span the full width and scale the images down together.

Usage:
  update-body.py check [name...]               exit 1 unless every shot (or each named one) is present and current
  update-body.py paths [name...]               print the image paths to upload, one per line
  update-body.py write <pr> <urls>             <urls> is upload.py's JSON {image path: url} (a file)
  update-body.py swap <pr> <urls> <name...>    replace only the named entries' blocks in `## Proof`

`check` is stale when a shot's head_sha differs from HEAD.
`swap` keeps every other block as it is. An image missing from <urls> keeps the URL its block
already holds, so a comparison can swap only its After. A pair is named by either device's name.
"""
import json
import os
import re
import subprocess
import sys
import tempfile
from pathlib import Path


def fail(msg):
    sys.exit(f"[pr-shots] {msg}")


def manifest():
    session = os.environ.get("CLAUDE_CODE_SESSION_ID") or fail("CLAUDE_CODE_SESSION_ID is not set")
    path = Path.home() / ".claude" / "shots" / session / "manifest.json"
    if not path.exists():
        fail(f"no shots for this session: {path}")
    return json.loads(path.read_text())


def run(*args):
    return subprocess.run(args, capture_output=True, text=True, check=True).stdout


def images(e):
    """The files to upload for an entry."""
    return {
        "shot": lambda: [e["image"]],
        "comparison": lambda: [e["before"], e["after"]],
        "video": lambda: [e["video"]],
        "video-comparison": lambda: [e["before"], e["after"]],
    }[e["kind"]]()


def check(entries):
    head = run("git", "rev-parse", "HEAD").strip()
    problems = []
    for e in entries:
        for image in images(e):
            if not Path(image).is_file():
                problems.append(f"{e['name']}: missing image {image}")
        if e.get("head_sha") != head:
            problems.append(f"{e['name']}: stale, shot at {str(e.get('head_sha'))[:8]}, HEAD is {head[:8]}")
    if problems:
        fail("\n".join(problems))


# Widths in px. Their sums exceed the description's width on purpose (see the module doc).
DESKTOP, MOBILE, SIDE = 1000, 300, 600  # SIDE: Before | After


def img(url, alt, width):
    return f'<img src="{url}" width="{width}" alt="{alt}">'


def video(url):
    return f'<video src="{url}" width="{SIDE}" controls muted></video>'


def table(heads, images):
    return ["| " + " | ".join(heads) + " |", "|" + " --- |" * len(heads), "| " + " | ".join(images) + " |", ""]


def pair_stem(e):
    m = re.fullmatch(r"(.+)-(desktop|mobile)", e["name"])
    return m.group(1) if e["kind"] == "shot" and m else None


def section(entries, urls):
    by_stem = {}
    for e in entries:
        stem = pair_stem(e)
        if stem:
            by_stem.setdefault(stem, {})[e["device"]] = e
    paired = {s for s, d in by_stem.items() if set(d) == {"desktop", "mobile"}}

    out, done = ["## Proof", ""], set()
    for e in entries:
        stem = pair_stem(e)
        if stem in paired:
            if stem in done:
                continue
            done.add(stem)
            d, m = by_stem[stem]["desktop"], by_stem[stem]["mobile"]
            out += [f"**{stem}**" + (f": {d['note']}" if d["note"] else ""), ""]
            out += table(["Desktop", "Mobile"], [img(urls[d["image"]], d["name"], DESKTOP),
                                                 img(urls[m["image"]], m["name"], MOBILE)])
        elif e["kind"] == "video":
            out += [f"**{e['name']}**" + (f": {e['note']}" if e["note"] else ""), "", urls[e["video"]], ""]
        elif e["kind"] == "video-comparison":
            out += [f"**{e['name']}**" + (f": {e['note']}" if e["note"] else ""), ""]
            out += table(["Before", "After"], [video(urls[e["before"]]), video(urls[e["after"]])])
        elif e["kind"] == "shot":
            out += [f"**{e['name']}**" + (f": {e['note']}" if e["note"] else ""), "", f"![{e['name']}]({urls[e['image']]})", ""]
        else:
            out += [f"**{e['name']}**" + (f": {e['note']}" if e["note"] else ""), ""]
            out += table(["Before", "After"], [img(urls[e["before"]], "Before", SIDE),
                                               img(urls[e["after"]], "After", SIDE)])
    return "\n".join(out)


def select(entries, names):
    """The named entries, a Desktop | Mobile pair's other half included."""
    if not names:
        return entries
    known = {e["name"] for e in entries}
    unknown = [n for n in names if n not in known]
    if unknown:
        fail(f"no shot named {', '.join(unknown)}; have {', '.join(sorted(known))}")
    stems = {pair_stem(e) for e in entries if e["name"] in names} - {None}
    return [e for e in entries if e["name"] in names or pair_stem(e) in stems]


def blocks(proof):
    """`**<heading>**` blocks of a Proof section, by heading."""
    parts = re.split(r"(?m)^(?=\*\*[^*\n]+\*\*)", proof)
    return {re.match(r"\*\*([^*\n]+)\*\*", p).group(1): p for p in parts if p.startswith("**")}


def swap(pr, urls_file, names):
    entries = manifest()
    chosen = select(entries, names)
    check(chosen)
    urls = json.loads(Path(urls_file).read_text())
    body = run("gh", "pr", "view", pr, "--json", "body", "-q", ".body").rstrip("\n")
    m = re.search(r"(?ms)^## Proof\n.*?(?=^## |\Z)", body)
    if not m:
        fail("the PR body has no `## Proof` section; use write")
    proof, old = m.group(0), blocks(m.group(0))
    groups = {}
    for e in chosen:
        groups.setdefault(pair_stem(e) or e["name"], []).append(e)
    for heading, group in groups.items():
        if heading not in old:
            fail(f"no **{heading}** block in the PR body; use write")
        files = [image for e in group for image in images(e)]
        held = re.findall(r"https://github\.com/user-attachments/assets/[\w-]+", old[heading])
        if len(held) != len(files):
            fail(f"**{heading}** holds {len(held)} uploads, the manifest has {len(files)}; use write")
        merged = {f: urls.get(f, h) for f, h in zip(files, held)}
        new = section(group, merged).removeprefix("## Proof\n\n").rstrip("\n") + "\n\n"
        proof = proof.replace(old[heading], new if old[heading].endswith("\n\n") else new.rstrip("\n") + "\n", 1)
    body = body[:m.start()] + proof + body[m.end():]
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as f:
        f.write(body.rstrip("\n") + "\n")
    run("gh", "pr", "edit", pr, "--body-file", f.name)
    final = run("gh", "pr", "view", pr, "--json", "body", "-q", ".body")
    missing = [u for u in urls.values() if u not in final]
    print(f"swapped {', '.join(groups)}" + (f"; missing {missing}" if missing else ""))
    sys.exit(1 if missing else 0)


def write(pr, urls_file):
    entries, urls = manifest(), json.loads(Path(urls_file).read_text())
    body = run("gh", "pr", "view", pr, "--json", "body", "-q", ".body").rstrip("\n")
    new = section(entries, urls).rstrip("\n")
    pattern = re.compile(r"^## Proof\n.*?(?=^## |\Z)", re.S | re.M)
    body = pattern.sub(new + "\n\n", body, count=1) if pattern.search(body) else f"{body}\n\n{new}"
    with tempfile.NamedTemporaryFile("w", suffix=".md", delete=False) as f:
        f.write(body.rstrip("\n") + "\n")
    run("gh", "pr", "edit", pr, "--body-file", f.name)
    final = run("gh", "pr", "view", pr, "--json", "body", "-q", ".body")
    count = final.count("user-attachments/assets/")
    expected = sum(len(images(e)) for e in entries)
    print(f"{count} uploads in the PR body, expected {expected}")
    sys.exit(0 if count == expected else 1)


def main():
    cmd = sys.argv[1] if len(sys.argv) > 1 else ""
    if cmd == "check":
        check(select(manifest(), sys.argv[2:]))
    elif cmd == "paths":
        print("\n".join(image for e in select(manifest(), sys.argv[2:]) for image in images(e)))
    elif cmd == "write" and len(sys.argv) == 4:
        write(sys.argv[2], sys.argv[3])
    elif cmd == "swap" and len(sys.argv) >= 5:
        swap(sys.argv[2], sys.argv[3], sys.argv[4:])
    else:
        fail(__doc__)


main()
