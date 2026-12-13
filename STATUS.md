# Project status — 2026-12-13

## Resume here
Active implementation: [feat/pyrogenesis-first-slice](https://github.com/jboehm1/age-of/tree/feat/pyrogenesis-first-slice), [draft PR #1](https://github.com/jboehm1/age-of/pull/1). Main is the design baseline, not a playable release. Read [AGENTS.md](AGENTS.md) and [docs/ROADMAP.md](docs/ROADMAP.md). Use the active branch for code.

## Evidence (not percent-complete estimates)
| Gate | State | Evidence |
|---|---|---|
| Gameplay spec, engine survey, art/UX, roadmap | Documented; calibration incomplete | docs/ |
| M0 / 0 A.D. 0.28.0 candidate | Conditional; OpenAoK CD route remains optional | docs/ENGINE_DECISION.md, docs/REMAKE_SURVEY.md |
| Mod generator | Implemented on active branch | rules/first_slice.json, tools/build_mod.py |
| Six synthetic generator tests | Passed local and GitHub Linux/Windows/macOS | [CI run 49104543457](https://github.com/jboehm1/age-of/actions/runs/49104543457) |
| Actual 0 A.D. installation + mod generation | PASS against real R28 package | [run 49108935303](https://github.com/jboehm1/age-of/actions/runs/49108935303) |
| Actual engine + screenshot execution | First run failed (executable path); fix committed, rerun in progress | [run 49109211603](https://github.com/jboehm1/age-of/actions/runs/49109211603) |
| Three additional evidence-check tests | PASS locally; CI pending at this snapshot | tools/check_evidence.py, tests/test_evidence.py |
| Native gameplay Mac/Windows | NOT RUN | no evidence |
| Online multiplayer | NOT RUN | no evidence |
| Medieval art, four ages, full economy/combat | NOT IMPLEMENTED in selected engine | M1 onward |
| Real screenshots of current branch | NOT YET AVAILABLE at this snapshot | check corrected run artifact; do not substitute a reference/mockup |

## New execution solution
Local chat container lacks the engine and cannot resolve public download hosts. The active branch now contains tools/engine_smoke.sh, tools/capture_match.sh and .github/workflows/engine-screenshot.yml. The GitHub runner uses Debian trixie backports (0.28.0), software GL + Xvfb, a real seeded random map, and stores raw PNG frames, package versions, generator hashes, game logs and replay evidence. Run 1 installed R28 and generated the four expected mod files from real data. The game executable was not on PATH; /usr/games/0ad is now explicit (commit ad1464610b1507b86a9cc2bd4e3fef449fe97ecd). Run 2 is the corrected attempt. This job is not a visual correctness test by itself. A screenshot of an error or menu is diagnostic, not gameplay proof. See actual run conclusion and inspect images; never claim it succeeded just because the workflow was committed.

## Next actions (in order)
1. Inspect latest engine-screenshot job and downloadable artifact; run python tools/check_evidence.py <artifact.zip> from active branch to check PNG structure, manifest, replay and mod identity. If failure: use actual generator/engine log and upstream data, patch only the failing compatibility issue, rerun. If screenshots exist, inspect each for loaded scene and overlay errors; keep evidence links + exact commit.
2. Confirm actual worker template/schema, roster, effective values in live engine, then add automated runtime assertions (T01/T02). Do not implement unrelated features before this gate.
3. Prove two real clients and native Mac/Windows. Record screenshot and replay metadata. Decide engine with scorecard after evidence; no original AoE data unless user chooses CD route.
4. Proceed with four ages, building prerequisites, economy, combat and medieval visuals in small PRs, per roadmap.

## Maintenance
After every meaningful iteration update this file (date, branch/PR, commit, tests actually executed, evidence URLs, open blockers and next action). If main and active branch diverge, active branch is authoritative for implementation; reconcile STATUS.md when merging. Never use speculative percentages or mark gameplay validated on generator/CI syntax tests alone. No private/proprietary files or generated upstream overlay in git.
