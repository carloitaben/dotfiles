---
name: pr-shots
description: Upload this session's screenshots, single shots and before/after comparisons, to a PR and add them to its description.
---

Put this session's screenshots into the PR description with a full-width table only where two images belong together: Desktop | Mobile for each `<stem>-desktop` + `<stem>-mobile` pair, Before | After for a comparison. Every other single shot is one captioned image. The screenshots come from `/shots`. A video entry (`clip.py`) is one captioned video; a video comparison is a Before | After table of two videos.

## 1. Resolve the PR

PR = the one passed in, else `gh pr view --json url,number,body` for the current branch.

**No PR: stop.** Say the branch has no PR and none was passed; the user opens one first.

Several PRs in one session: run steps 2 to 4 once per PR, on its branch, with that PR's store (`CLAUDE_CODE_SESSION_ID=pr-<number>`, see the `/shots` store).

## 2. Get current shots

```
python3 -I ~/.dotfiles/.claude/skills/pr-shots/update-body.py check
```

It fails when this session has no shots, an image is missing, or a shot was taken at an older commit than HEAD. On failure, read and follow `~/.dotfiles/.claude/skills/shots/SKILL.md` for the missing or stale shots (what the user asked to shoot when summoning this skill chooses them), then run `check` again.

Done when `check` passes.

## 3. Upload

```
python3 -I ~/.dotfiles/.claude/skills/pr-shots/update-body.py paths | xargs python3 -I ~/.dotfiles/.claude/skills/pr-shots/upload.py <pr-url> > <scratchpad>/urls.json
```

All files in one call (png, jpg, webm). It prints JSON `{image path: url}` and clears the comment box it used. It runs in agent-browser's own headless browser, so the user can keep working.

Needs the `gh` agent-browser session signed in to GitHub (profile `~/.agent-browser/profiles/gh`). The script exits at once with the setup command when it is not. One-time setup: run that command, sign in, close the window.

Never click Comment or submit anything by other means.

Failure: report the error; the user may need to clear the PR's comment box by hand.

## 4. Update the PR description

```
python3 -I ~/.dotfiles/.claude/skills/pr-shots/update-body.py write <pr> <scratchpad>/urls.json
```

It replaces the `## Proof` section, else appends it, in the table layout above. Name a responsive pair `<stem>-desktop` and `<stem>-mobile` so it lands in one Desktop | Mobile table.

Done when it reports every image in the PR body (exit 0).

## Retaking some shots

When the PR's `## Proof` already holds every shot and only some were retaken, pass their names to steps 2 to 4 so the rest stay as they are, even when they are older than HEAD:

```
python3 -I ~/.dotfiles/.claude/skills/pr-shots/update-body.py check <name>...
python3 -I ~/.dotfiles/.claude/skills/pr-shots/update-body.py paths <name>... | xargs python3 -I ~/.dotfiles/.claude/skills/pr-shots/upload.py <pr-url> > <scratchpad>/urls.json
python3 -I ~/.dotfiles/.claude/skills/pr-shots/update-body.py swap <pr> <scratchpad>/urls.json <name>...
```

`swap` rewrites only those entries' blocks. To replace one image of a comparison (only the After), upload just that file: an image left out of `urls.json` keeps its current URL. Done when `swap` reports each name swapped (exit 0).

