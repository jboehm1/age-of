# M0 / experimental M1 first slice — 2026-12-13

## Decision and evidence
OpenAoK is still a fidelity candidate; original CD data was not supplied and accepting a CD dependency has not been decided. The standalone spike therefore starts with 0 A.D. Release 28 (0.28.0), not a final engine choice. No fork of upstream yet. Official release information: https://play0ad.com/new-release-0-a-d-release-28-boiorix/ ; command flags: https://github.com/0ad/0ad/blob/master/binaries/system/readme.txt . Release 28 changes civilian naming/appearance; detect either known civilian template spelling from civ start roster. Upstream metadata and templates must be checked against a real installed R28 package before approving this spike.

Local environment: Python 3.13.5, no pyrogenesis/0ad binary found, git ls-remote to GitHub failed with DNS resolution error. No actual engine installation, original game files, or native Mac/Windows test available. No game screenshot generated or claimed.

## Implemented code
rules/first_slice.json seeds provisional worker and opening rules (G01/G03), tools/build_mod.py generates an overlay locally using installed public data; preserves actor and parent, updates Gaul start roster and worker cost/HP/train time/pop/carry/five gathering rates; source and output SHA256 recorded. No 0 A.D. source data or art redistributed. Does not implement four ages, new buildings, dedicated scout behavior, complete gathering rules, gold UI rename, speed, medieval art, or custom network changes. Other civs unchanged. Stock map scripts may ignore StartEntities; worker stat overrides may be affected by upstream modifiers. Metal is engine's internal name for intended gold. Actual engine schema, inheritance, effective gather rates and roster are unverified.

## Executed tests
Command: python -m unittest discover -s tests -v
6 tests passed in 0.037s on local Linux/Python 3.13.5 with synthetic upstream fixtures: patch/preserve actor, byte reproducibility, wrong version, missing scout, no overwrite, unpacked source. These are generator tests only, not T01/T02 engine acceptance. CI configured for Linux/Windows/macOS Python, status unverified until run. No gameplay, frame-rate, real multiplayer or engine license score claimed.

## Next mandatory gate
Run generator against a legally installed R28 public folder, record source hashes; load mod and validate XML/schema/tech modifiers in engine. Use random land map with Gauls both sides; confirm TC/3 workers/1 cavalry on spawn, cost, HP, training time, carry and observed deposits. Confirm baseline control run, then compare. Host and join two real clients with identical mod hashes. Capture screenshot and engine logs. Test speed adjustment, phase prerequisites and territory removal in separate PR. Compare against OpenAoK if user has legal CD; if no standalone path or visual fidelity is poor, evaluate OpenRA. Keep all results and blockers, no invented scorecard numbers.

## Licensing
Upstream 0 A.D. code GPL, art CC BY-SA with exceptions: https://play0ad.com/game-info/project-overview/ . This PR ships original generator code and numerical rules only, not upstream files. Generated overlay contains modified upstream data; keep local until license/attribution obligations and owner project license are resolved. No proprietary Microsoft assets.
