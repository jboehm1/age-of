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
| Actual engine + screenshot execution | PASS: mod loaded, seeded match advanced to turn 269, three raw frames inspected | [run 49109211603](https://github.com/jboehm1/age-of/actions/runs/49109211603) |
| Three additional evidence-check tests (9 Python tests total) | PASS locally and cross-platform CI | [CI run 49109333211](https://github.com/jboehm1/age-of/actions/runs/49109333211) |
| Native gameplay Mac/Windows | NOT RUN | no evidence |
| Actual two-client loopback network | PASS for connection, same match, mods, seeds and common replay commands through 542 turns; no successful player commands | [run 49118705324](https://github.com/jboehm1/age-of/actions/runs/49118705324) |
| Multiplayer replicated gather/train orders, worker HP and production | PASS: both clients synchronized 143 common turns; 3x25 HP -> 4x25 HP, food 300 -> 250 | [run 49121914874](https://github.com/jboehm1/age-of/actions/runs/49121914874) |
| Wood deposit runtime gate | PASS at 38.4 simulated seconds, wood 300 → 330 | [run 49131528404](https://github.com/jboehm1/age-of/actions/runs/49131528404) |
| Public internet / browser multiplayer | NOT RUN | no evidence |
| Native install/launch helper | Implemented; synthetic launcher tests passed | [PLAY.md](https://github.com/jboehm1/age-of/blob/feat/pyrogenesis-first-slice/docs/PLAY.md) |
| All Python regression tests | 19 passed on Linux, Windows and macOS | [CI run 49118806077](https://github.com/jboehm1/age-of/actions/runs/49118806077) |
| Medieval art, four ages, full economy/combat | NOT IMPLEMENTED in selected engine | M1 onward |
| Real screenshots of current branch | PASS: 3 x 1280x720 from actual idle opening | [download evidence](https://github.com/jboehm1/age-of/actions/runs/49109211603/artifacts/16674805217) (expires 2026-12-27) |

## New execution solution
Local chat container lacks the engine and cannot resolve public download hosts. The active branch now contains tools/engine_smoke.sh, tools/capture_match.sh and .github/workflows/engine-screenshot.yml. The GitHub runner uses Debian trixie backports (0.28.0), software GL + Xvfb, a real seeded random map, and stores raw PNG frames, package versions, generator hashes, game logs and replay evidence. Run 1 installed R28 and generated the four expected mod files from real data. The game executable was not on PATH; /usr/games/0ad is now explicit (commit ad1464610b1507b86a9cc2bd4e3fef449fe97ecd). Run 2 succeeded, with replay explicitly recording Ironwood 0.1.0 and engine 0.28.0, match ID D601658DF26ECA62, max turn 269, map Alpine Lakes seed 42. Visual inspection confirms intended opening of 3 workers + cavalry + civic centre; HUD population 4/20 (300). No actual player orders were tested. Stock 300 each, cap 300, speed 1 and ancient art/UI are upstream defaults, not final target. This job is not a visual correctness test by itself. A screenshot of an error or menu is diagnostic, not gameplay proof. See actual run conclusion and inspect images; never claim it succeeded just because the workflow was committed.

## Next actions (in order)
1. Initial two-client run passed network gate (542 common turns, same match ID AA81471EFB4D49EC, same mod/seed/commands), failed orders gate (zero recorded gather/train), and failed artifact upload (EACCES on guest-state). Patch in commits 6f15fac0c0b38a0b0f8e3715906cc01abc7284ee through fa81e180cf1fb7d39086f547a96e38cf9968003e introduces a CI-only GUI driver issuing normal network commands, host state snapshots, completed-action checker and evidence permissions fix. Inspect run 49121914874; do not claim new runtime checks passed before logs and screenshots are reviewed. Intermediate run 49121879460 was triggered before check_runtime.py existed; use final run instead.
2. Validate effective worker stats and gathering in live engine (T01/T02); opening roster observed but not exhaustive. Do not implement unrelated features before this gate.
3. Finish loopback playtest and prove actual networked native Mac/Windows clients. Record screenshot and replay metadata. Decide engine with scorecard after evidence; no original AoE data unless user chooses CD route.
4. Proceed with four ages, building prerequisites, economy, combat and medieval visuals in small PRs, per roadmap.

## Maintenance
After every meaningful iteration update this file (date, branch/PR, commit, tests actually executed, evidence URLs, open blockers and next action). If main and active branch diverge, active branch is authoritative for implementation; reconcile STATUS.md when merging. Never use speculative percentages or mark gameplay validated on generator/CI syntax tests alone. No private/proprietary files or generated upstream overlay in git.

## Owner clarification (2026-12-13)
Low-disk Mac installation and browser access are important; native route requires upstream 0 A.D. (~4 GB official requirement) and small local mod. Browser candidates documented in docs/DISTRIBUTION.md, not integrated or tested. Classic, simple AoE II-style art/camera/HUD is mandatory (docs/ART_UX.md); current ancient 0 A.D. visual assets remain placeholders. No interactive browser Ironwood deployment or native Mac gameplay verified.

## Updated owner direction
Richer 0 A.D. graphics acceptable if performance remains good; preserve readable classic RTS presentation. Independent online game is the goal. Native private match remains the first validation gate, then browser multiplayer feasibility using existing ports/Specula-style server-side simulation. Specula public demo supports vanilla R28 only, no mods; no browser Ironwood deployment or multiplayer test yet. See DISTRIBUTION.md. No paid hosting authorized.

## Latest implementation — 2026-12-13
- tools/play.py installs the generated mod safely and supports menu, solo, host and join. Explicit upstream paths required; no overwrite of a differing existing mod. Actual native launch from the helper is not yet verified.
- tools/multiplayer_smoke.sh launches separate engine processes/X displays and issues real mouse/keyboard commands; tools/check_playtest.py compares match identity, mod, map, completed common commands, gather and worker-train orders. Synthetic positive/negative cases pass; actual run must still be inspected.
- 19 total Python tests confirmed in CI on Linux/macOS/Windows, including 5 replay-checker and 5 installer/launcher tests. [CI evidence](https://github.com/jboehm1/age-of/actions/runs/49118806077). This is not a full gameplay test count.
- User-facing instructions: [PLAY.md](https://github.com/jboehm1/age-of/blob/feat/pyrogenesis-first-slice/docs/PLAY.md). Full release is not complete; four ages, medieval conversion, complete balance and browser play are still open.

## Owner acceptance threshold — latest instruction
Owner requests a near-complete game (at least 90%) before a completion report. This is a release acceptance target, not a time estimate or subjective percentage. See docs/RELEASE_GATES.md for scoring. Do not equate tool/test coverage or upstream features with completed adapted gameplay. Current build is still far below 90%; no claim of completion. Latest corrected multiplayer workflow: https://github.com/jboehm1/age-of/actions/runs/49121914874 .

## Latest handoff and runtime evidence
Read [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md) for exact prior development setup, branch, dependencies, Docker commands, GitHub workflow/API procedures, code map, evidence and next actions. Corrected multiplayer run 49121914874 completed with network_gate=true and orders_gate=true, runtime_gate=false solely because wood deposit was not yet observed (simulation time 27.6 s). The actual runtime confirms initial 3 workers at 25 HP, fourth worker spawned at 25 HP, 50 food spent, identical common commands through turn 143. [Raw artifact](https://github.com/jboehm1/age-of/actions/runs/49121914874/artifacts/16679846121), expires 2027-01-12. Artifact upload permissions are fixed. Commits 9bf86eeee3b6523550ad46931e7c06946e466434 and 72b6835a880186a623cecf2f8ecc94a18fb3ab54 extend wait and state sampling; [latest run](https://github.com/jboehm1/age-of/actions/runs/49131528404) was in progress at handoff. [Latest Python CI](https://github.com/jboehm1/age-of/actions/runs/49131528376) passed. Inspect new runtime before proceeding. No 90% completion claim, no work persists after chat ends apart from explicitly triggered finite CI jobs.

## Economy and playable overlay iteration

- Verified [run 49131528404](https://github.com/jboehm1/age-of/actions/runs/49131528404) at `72b6835` from its [raw artifact](https://github.com/jboehm1/age-of/actions/runs/49131528404/artifacts/16683838219). In match `DE864E22B5CDEC30`, food went 300 → 250, workers went 3 → 4 (all 25 HP), and wood went 300 → 330 at 38.4 simulated seconds. The final replays share 197 completed turns, with all 197 state hashes equal (including 10 full hashes). Inspected four actual 1280×720 host and guest frames. The host HUD confirms the post-order population and stocks.
- This change extends the live playtest to log carrying and stock deposits for wood, berries, stone and metal, compares the clients' actual replay state hashes, and makes the screenshot job launch from the downloadable R28 overlay ZIP. The expanded runtime and ZIP launch are pending Actions evidence. Baseline wood success gives no credit for the remaining construction, population, queue and cancellation checks.
- Local checks passed: Python regression suite, JS syntax, shell syntax and whitespace. The local executor has neither Docker nor a Docker daemon. Reproduce in the existing Docker-backed Actions jobs described in [docs/ENVIRONMENT.md](docs/ENVIRONMENT.md).

## Construction and queue runtime iteration

- [Commit `fe4dc34`](https://github.com/jboehm1/age-of/commit/fe4dc345452b1cc12e99925b0fd2b162ecb20bfd) triggered [four-resource multiplayer](https://github.com/jboehm1/age-of/actions/runs/49137662421) and [the overlay boot test](https://github.com/jboehm1/age-of/actions/runs/49137662523). The overlay boot and artifact upload jobs succeeded. Raw package, replay and frame review is pending. The resource job is still running.
- The next two-client test drives guest construction in parallel with host gathering. It checks obstructed placement, payment and foundation cancellation, interruption and resumption with multiple villagers, house capacity, ordered production, two cancellation/refund cases and a completed unit. Resource and construction acceptance remain pending actual game logs. Repair, depletion, saturation, resource variety and map fairness still need separate coverage.

## Four-age, military and medieval preview iteration

- Added Brookstead, Charter, Citadel and Crown progression to the existing mod. Three advances use completed structure prerequisites, queued research, resource costs and simulated durations. Added four original worker research options. Per-player cap defaults to 200 (75/100/150/200 options), with Classic 1.7× and Enhanced 2.0× settings. The standard starting stock is still 300 per resource.
- Added nine provisional land roles across the barracks, range, stable and arsenal with native damage, resistance and class bonuses. The new runtime trials exercise guard training, a spear counter, unbonused melee and an archer projectile through ordinary player orders.
- Added a separately versioned medieval preview using 22 hash-verified assets from Millennium A.D. v0.28.5. The preview changes the civic centre, house and storehouse. Credits ship in the mod. Other unit and building art remains open.
- This change runs the four ages and the population cap in a fixed-seed R28 fixture that starts with 5,000 of each stock. The separate combat fixture starts with isolated opponents. Costs, technology times and combat components are unchanged in the fixtures. Both use the running game, emit screenshots, replay and state assertions, and require successful Actions results before they earn acceptance.
- Package baseline inspected at `fe4dc34`: [playable overlay](https://github.com/jboehm1/age-of/actions/runs/49137662523/artifacts/16686685190), [raw frames and replay](https://github.com/jboehm1/age-of/actions/runs/49137662523/artifacts/16685534867). The ZIP is 10,860 bytes (SHA-256 `be5f6da7d143fd21847b2e194bf4bd9bd3b1b516696ba760b45151088299f59d`). Debian R28 ran the extracted build for 326 turns, match `C5D8235721017CA5`. The current development ZIPs must pass their own boot and visual review.
- A local R28 loopback run showed that process order can differ from player-slot order. This iteration collects role markers from both processes and pins the Alpine Lakes biome as well as the map and AI seeds.

## Verified Actions results and follow-up — 2026-12-13

Head `4c2d4781fb27d129b1163011362a9094a9ea8565`:
- [Real multiplayer playtest 49138253533](https://github.com/jboehm1/age-of/actions/runs/49138253533): network, orders, runtime and construction gates all true in actual job logs. Construction included collision rejection, paid foundation cancellation/refund, interruption/resumption, house capacity and queue checks. [Raw multiplayer evidence](https://github.com/jboehm1/age-of/actions/runs/49138253533/artifacts/16686666159). Loopback, not WAN or native Mac/Windows.
- [Real gameplay 49138253595](https://github.com/jboehm1/age-of/actions/runs/49138253595): combat job passed; spear hit cavalry for 15.41835 HP vs infantry 5.832 HP, archer hit for 7.29 HP, guard trained at 70 HP. Progression gate true: all three advances paid/queued/completed, building prerequisites and unlocks checked, worker wood rate 0.39 -> 0.4485 after research. This is a rich-start fixture, not a complete normal match. Population cap gate false: overflow blocked and cancelled/refunded, exact-cap batch reserved all 25 slots, but final cancellation/release snapshot missing at end of run. [Raw progression evidence](https://github.com/jboehm1/age-of/actions/runs/49138253595/artifacts/16687280603).
- [Screenshot and packaging workflow 49138253553](https://github.com/jboehm1/age-of/actions/runs/49138253553) succeeded, as did [generator checks 49138253541](https://github.com/jboehm1/age-of/actions/runs/49138253541). [Medieval preview overlay](https://github.com/jboehm1/age-of/actions/runs/49138253553/artifacts/16685949594) and [raw medieval frames](https://github.com/jboehm1/age-of/actions/runs/49138253553/artifacts/16685899133) available; these latest PNGs have not been independently viewed in this session.
- Follow-up commit `0f9172542b0a2ccd6afaf820c71b9e0960587afc` increases progression capture polling from 500 to 750 iterations only. The previous run reached cap reservation near the end of its wall-clock budget, so timeout is a plausible explanation, not a proven cause. Assertions, combat budget, game rules and timings unchanged. Verify fresh Actions results; if the final snapshot is still missing, inspect raw engine log for cancellation/driver exceptions and actual queue state rather than weakening checks.
- Current chat runtime has no Docker or installed 0 A.D.; public GitHub DNS fails. Used authorized GitHub connector to inspect actual Actions job logs and commit the follow-up. No new runtime pass or screenshots claimed until verified.

Browser architecture clarification: retain Pyrogenesis as sole authoritative simulation. Three.js (https://threejs.org/) is a rendering library, not a replacement RTS engine. Compare existing SourceQuest WASM port and Specula-style server-side simulation first; use Three.js only as a possible browser presentation layer if existing frontend cannot be legally reused or adapted. Browser frontend must filter fog-sensitive state server-side and validate orders; benchmark real asset cache, network, GPU and server CPU. No browser build or paid deployment in this iteration. Release threshold and mandatory gates unchanged.
