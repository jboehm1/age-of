# Implementation roadmap and release gates
All items OPEN; no engine spike, native build or screenshot has been executed in this repo. Do not mark complete without logs. Work in feature branches with small PRs, preserve main.

| Stage | Deliverable | Acceptance |
|---|---|---|
| M0 | Engine spikes + license manifest | Spike 0 conditional on CD route, then A/B as needed (see REMAKE_SURVEY.md); scorecard, pin version, screenshots, proof of two clients and worker/age mechanics |
| M1 | Data model + generic faction + land map | G01–05: start, scout, all resources, carry/dropoff, construction, pop, queues, four ages, basic tech |
| M2 | Combat and navigation | G06–07: unit lines, class armor/counters, projectiles, walls, formations, fog, elevation, healing, siege |
| M3 | Full economy/AI | trade, relics, monks, farming, multiple AI difficulties, deterministic map and valid orders |
| M4 | Multiplayer | 1v1/2v2/8-slot, Windows+Mac, version handshake, latency, replay, save/resume, reconnect if supported or implement/document |
| M5 | Art/UX | all storyboard scenes, consistent medieval art, animation, screenshots from running build, UI scaling and sound |
| M6 | Civs/content | original distinct factions (start 3, expand toward 13), unique tech, naval, map varieties, editor, scenarios |
| M7 | Release | installers .exe/.app or tested mod installation, pinned checksums, attribution, docs, CI, no critical bugs |

## Test IDs
T01 fixed-seed start resources and fair generation; T02 gather/carry/deposit and depletion; T03 building collision, cancel/refund, repair, multi-worker; T04 pop cap and queue; T05 age and tech prerequisites/time/effects; T06 class armor/counter/reload/accuracy/projectile; T07 hill, siege, garrison, conversion, trade/relic; T08 walls, gates, path/formation, blocked destination; T09 fog/hidden target/ally vision; T10 win/resign/team/wonder/relic; T11 AI legal actions and 10 seeded AI-vs-AI complete matches; T12 deterministic replay or authoritative reconciliation; T13 Windows/macOS 1v1 and 2v2 via LAN then actual internet (100ms RTT, 1% packet loss as test target, document network mode); T14 disconnect/reconnect/version mismatch, no silent desync; T15 save/load or documented feature gap; T16 art screenshot gate; T17 malformed/unauthorized commands, queue spam, no hidden data exposure beyond inherent lockstep limitation; T18 packaging clean install/uninstall with no dev tools; T19 classic calibration metrics; T20 accessibility/hotkeys/resolution.

Performance targets (not measured): 60 FPS desired at 1080p on documented baseline hardware, 30 FPS minimum at 2x200 units, benchmark 4x200 and 8x200 separately; report 1% lows, simulation tick budget, memory, network bandwidth, install size. 30-minute real multiplayer soak, zero desync/crash. No extrapolation from headless to native rendering. Include Mac Intel and arm64 if hardware/CI permits; otherwise state explicit untested architecture. Measure disk use; keep base engine separate from mod where useful. CI unit/simulation fixtures, schema validation, lint, pinned dependency license audit, build matrix and artifacts. Test actual internet manually if CI cannot.

## First coding PR
Read AGENTS.md. First evaluate OpenAoK as specified in REMAKE_SURVEY.md if user-owned CD route is acceptable. Otherwise install/pin 0 A.D. Release 28 or verified newer stable; create minimal mod, no huge assets committed; run smoke tests, two clients, save actual screenshots and license notes. Add reproduction commands and outputs. If fails, document and run OpenRA spike. Only after decision implement G01–G05. Do not implement all milestones in one unreviewable commit.
