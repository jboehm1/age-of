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

## Cloud execution — 2026-12-13
First real-engine attempt: [run 49108935303](https://github.com/jboehm1/age-of/actions/runs/49108935303), commit 42c218e4bf044a5b1535623605e2585bebf5d7d7. The actual Debian packages 0ad 0.28.0-3~bpo13+1 and 0ad-data 0.28.0-1~bpo13+1 installed successfully. Mesa llvmpipe OpenGL 4.6 was available in Xvfb. The generator processed real public data and wrote all four expected files, including gaul/support_civilian.xml, with recorded hashes. This proves generator input compatibility with installed R28, not engine schema/gameplay compatibility.

Failure: engine.log says "bash: line 4: 0ad: command not found". Debian installs /usr/games/0ad, outside this runner's PATH. Fixed with explicit path in commit ad1464610b1507b86a9cc2bd4e3fef449fe97ecd. [Corrected run 49109211603](https://github.com/jboehm1/age-of/actions/runs/49109211603) is in progress at this snapshot. No screenshot was produced in run 1. [Diagnostic artifact](https://github.com/jboehm1/age-of/actions/runs/49108935303/artifacts/16673694768).

Added tools/check_evidence.py to check artifact ZIP structure, generator manifest, valid PNG chunk CRCs, replay advancement and presence of Ironwood in replay header (format to be confirmed in real R28 output); 3 new local tests passed. It rejected run 1 as expected. Run python tools/check_evidence.py <artifact.zip>; exit 0 only for structural gate, never substitutes human visual review. Six original generator tests passed on GitHub Ubuntu, Windows and macOS: [run 49104543457](https://github.com/jboehm1/age-of/actions/runs/49104543457). Actual Mac/Windows engine gameplay still untested.
