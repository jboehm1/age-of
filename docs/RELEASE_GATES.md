# Release acceptance gates (owner target: at least 90%)
This is a proposed objective acceptance rubric, not a current completion estimate. Score only evidence-backed completed gates. Each row is binary until its listed checks pass; no credit merely for a plan, upstream feature, screenshot mockup, synthetic tests or ongoing workflow. Update STATUS.md with exact commit, test commands, evidence and deficiencies. If scope changes, get owner agreement instead of lowering the denominator.

| Gate | Weight | Acceptance evidence |
|---|---:|---|
| Engine foundation and reproducible builds | 8 | Pinned engine, two legal reproducible installations, actual match and verified logs/screenshots, documented license obligations |
| Opening and economic loop | 12 | T01–T04; live worker stats, gather/carry/deposit, construction, pop, queues and cancellation tested |
| Four ages and full technology progression | 12 | T05; all four ages, costs, prereqs, durations and unlocks in an actual match |
| Land combat, navigation, counters | 14 | T06/T08; complete core lines, siege, armor classes, formations, wall/gate pathing and combat acceptance |
| Map, fog, win conditions, AI | 12 | T09–T11; seeded land maps, teams, conquest/relic/wonder and AI matches |
| Advanced economy and naval | 7 | T07; trade, relics, conversion, garrison, ships, fishing and water combat |
| Medieval graphics and classic UX | 12 | T16/T20; licensed coherent medieval assets, actual four-age and combat screenshots, playable camera/HUD/hotkeys |
| Online multiplayer | 12 | T12–T14/T17; real Mac + PC private remote match, synchronized commands/state, 30 min soak, version checks, security limits |
| Distribution and performance | 8 | T18; native Mac/Windows installation; documented browser feasibility and actual browser multiplayer if declared part of release; measured FPS/cache/size |
| Calibration and release evidence | 3 | T19; reference build, independent measured fixtures, reproducible test artifacts, known limitations and attribution |

Total 100. At least 90 is necessary but not sufficient: actual complete four-age match, recognizable medieval visuals, Mac/Windows remote multiplayer, reproducible installation and license compliance are mandatory and cannot be traded for other points. Browser access is an explicit user preference; do not silently waive it: agree on native-only scope if browser support is unavailable. No public release or paid hosting without owner approval. Do not claim exact AoE II parity unless reference calibration supports it.

At creation, live native Linux opening and initial loopback connection are evidenced, but multiple subchecks and nearly all product gates remain open. No 90% claim.
