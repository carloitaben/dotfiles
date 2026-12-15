# React debugging with agent-browser

Run `agent-browser --help` and `agent-browser react --help` for current `react ...` subcommands.

## Remount vs re-render

STRICT: to tell a genuine remount (lost fiber/state) from a normal re-render, ONLY use:

1. `react renders start`
2. trigger the action
3. `react renders stop --json`

A row with `Mounts > 0, Re-renders: 0` is a real remount.

NEVER, measure renders with counters (`console.count`/`console.log` in component bodies, temporary or not). Use ONLY `react renders start` / `stop --json`.

To cross-check a count or get a per-commit breakdown, ask the user for a DevTools Profiler export: do they record and provide one, or should the agent record it?

User records: tell them to record with "Record why each component rendered while profiling" OFF (DevTools 8.0.0 crashes with it on, facebook/react#37733) and save it to the Desktop (macOS blocks Downloads).

Agent records: run `scripts/record-react-profile.sh <url> [field-label]`. It drives the user's real Chrome (React DevTools extension installed) through agent-desktop, focuses then blurs the field, saves the export to the Desktop and runs the parser. Read the script header for prerequisites. The run takes ~40s of physical input, so ask the user to hand over the machine first, with the page already logged in in Chrome.

Summarize an export with `python3 -I scripts/parse-devtools-profile.py before.zip after.json` (accepts .zip or .json; per commit: fibers, ms, updaters, top components, plus totals). Compare before/after.

When a dev-server trace looks wrong, re-record on a production-like build with the profiling React (alias `react-dom/client` to `react-dom/profiling`, `minify: false`): React's dev build deep-reads changed props for its Performance tracks, which can flag every key of RHF's `formState` proxy as subscribed.

NEVER compare fiber IDs across separate `react tree` snapshots as remount evidence. `react tree` reassigns fresh sequential IDs on every walk regardless of whether anything remounted, so an ID changing proves nothing.

`react tree` / `react inspect` are fine for locating a fiber or reading current props/hooks, never for mount-vs-rerender proof.
