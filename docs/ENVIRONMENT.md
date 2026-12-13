# Development environment and agent handoff
Last updated 2026-12-13. This is the actual development/verification setup, not a proposed architecture. Read root STATUS.md for changing results and docs/RELEASE_GATES.md for completion criteria.

## 1. Repository and working branch
- Repository: https://github.com/jboehm1/age-of
- Implementation: feat/pyrogenesis-first-slice, draft PR #1. Main contains design/handoff documents; do not start implementation on main or recreate the earlier browser alpha.
- Clone in an ordinary internet-enabled development environment:
  ```bash
  git clone -b feat/pyrogenesis-first-slice https://github.com/jboehm1/age-of.git
  cd age-of
  git log -5 --oneline
  python -m unittest discover -s tests -v
  ```
- The previous ChatGPT environment was a restricted Linux sandbox, Python 3.13.5, without installed Pyrogenesis and with public GitHub clone/download DNS blocked. The connected GitHub API was used to read/update files, commit and inspect Actions jobs/artifacts. The sandbox is not a permanent build machine. No secret tokens, persistent game server or local-only engine fork is required. All durable implementation files are in Git. For a new agent with normal Git/terminal/network access, clone directly and use Docker or native installation. If network is blocked, use the authorized GitHub connector and remote Actions as before. Do not copy credentials into files.
- Python generator/launcher uses standard library only (3.10+; GitHub CI Python 3.12). CI runs on ubuntu-latest, windows-latest, macos-latest. These tests are not native game tests.

## 2. Actual engine runtime
| Component | Observed setup |
|---|---|
| Engine | 0 A.D. / Pyrogenesis Release 28, 0.28.0 |
| Engine package | Debian trixie-backports 0ad 0.28.0-3~bpo13+1 (observed; script validates 0.28.0) |
| Game assets | Installed upstream 0ad-data, not committed to this repo |
| CI host | GitHub-hosted ubuntu-latest, Docker |
| Container | debian:13 (trixie), x86-64 in observed runs |
| Engine binary | /usr/games/0ad (not always on PATH) |
| Installed public mod | /usr/share/games/0ad/mods/public with mod.json and public.zip |
| Runtime user | non-root game, HOME=/home/game |
| Renderer | Mesa llvmpipe software GL, LIBGL_ALWAYS_SOFTWARE=1 |
| Display | Xvfb, 1280x720x24, GLX; multiplayer :91 and :92 |
| Audio | SDL_AUDIODRIVER=dummy, -nosound |
| Tools | Python3, Xvfb, xauth, x11-utils, xdotool, ImageMagick, libgl1-mesa-dri, mesa-utils, fonts-dejavu-core |
| Network | Two real clients on 127.0.0.1 in the same container; not WAN |
| Game test | random/alpine_lakes, map/AI seed 42, size 192, Gauls, two players |
| Upstream source | https://gitea.wildfiregames.com/0ad/0ad ; official download https://play0ad.com/download/ |

Debian repository: deb http://deb.debian.org/debian trixie-backports main. Provisioning script installs engine and data; version may become unavailable in future, do not silently change engine version. Record dpkg-query package versions and generated hashes. Container tag and apt repo are not immutable pins; for release reproducibility pin image digest/package snapshot after verification. No GPU or actual Windows/Mac game testing has been done in this CI container.

## 3. Reproduce actual graphical runs
From checkout root, on Docker-enabled Linux (Docker Desktop may work on Mac/PC; not tested):
```bash
mkdir -p evidence
git rev-parse HEAD > evidence/git-commit.txt
docker run --rm -v "$PWD:/src:ro" -v "$PWD/evidence:/evidence" debian:13 bash /src/tools/engine_smoke.sh capture
```
For multiplayer use a fresh evidence directory, not the previous run's files:
```bash
mkdir -p evidence-mp
git rev-parse HEAD > evidence-mp/git-commit.txt
docker run --rm -v "$PWD:/src:ro" -v "$PWD/evidence-mp:/evidence" debian:13 bash /src/tools/engine_smoke.sh playtest
```
The code checkout is read-only in /src; only evidence is writable. Scripts provision dependencies, generate the mod locally, set display/user environment and launch the real engine. The artifact-permissions fix in engine_smoke.sh ensures directories are readable by the CI uploader even on failure. Avoid root game execution. Use new output directory for each run. On ARM host, x86-64 emulation may be slower; do not call performance equivalent.

GitHub workflows:
- .github/workflows/test.yml: Python regression matrix.
- .github/workflows/engine-screenshot.yml: actual single-client capture.
- .github/workflows/engine-playtest.yml: two-client replay and observed game state.
Relevant pushes to the active branch trigger jobs. workflow_dispatch is present but a workflow may need to exist on default branch for manual dispatch; push a relevant legitimate change if needed. Use Actions run page, inspect failed job stdout, download named artifact. With gh authenticated in a normal environment:
```bash
gh run list --branch feat/pyrogenesis-first-slice
gh run view 49121914874 --log
gh run download 49121914874 -n multiplayer-playtest-evidence -D evidence-old
```
If using GitHub API tools, fetch commit workflow runs (push event), list run jobs, fetch failed job logs, list artifacts, download artifact. No need for access to prior chat sandbox. Actions is finite validation infrastructure, NOT a permanent web game host.

## 4. Code map
- rules/first_slice.json: independent provisional numeric values.
- tools/build_mod.py: loads installed public.zip or unpacked files, patches Gaul start roster and worker XML, writes deterministic overlay + SHA256 manifest. Preserves inherited actor. No upstream or Microsoft data in Git.
- tools/play.py: native install/launch helper; idempotent install, refuses differing existing overlay. docs/PLAY.md documents Mac/PC paths, menu/solo/host/join. Native launch not yet tested on those OSes.
- tools/capture_match.sh: solo seeded match against Petra; raw PNG framebuffer captures, replay, logs.
- tools/multiplayer_smoke.sh: independent XDG roots under /home/game/ironwood-playtest/{host,guest}, two X displays, local host/join. The test appends tools/ci_session.js to a locally extracted GUI session script, copies identical instrumented overlay to both clients, then launches them. This is **CI-only**, never included in normal mod generation or installation.
- tools/ci_session.js: host GUI driver uses regular Engine.GuiInterfaceCall and Engine.PostNetworkCommand APIs, not simulation cheats. Records IRONWOOD_CI JSON snapshots, selects visible wood resource, sends gather/train. Never ship this driver as gameplay automation.
- tools/check_playtest.py: checks two replay headers, match identity/seed/mod/human names, identical completed common commands, gather and train orders.
- tools/check_runtime.py: actual state assertions (3 starting workers, 25 HP each, fourth spawned, food spent, wood deposited).
- tools/check_evidence.py: structural single-client artifact validation; visual inspection still required.
- tests/: synthetic fixtures test generator/launcher/evidence parsers separately from runtime.

## 5. Evidence and known issues (as of this handoff)
- Successful solo execution: https://github.com/jboehm1/age-of/actions/runs/49109211603 ; raw screenshots https://github.com/jboehm1/age-of/actions/runs/49109211603/artifacts/16674805217 (expires 2026-12-27). Engine mod loaded, seed 42, 269 turns; 3 raw images inspected, opening 3 villagers, cavalry, centre. Not medieval conversion yet.
- First multiplayer run https://github.com/jboehm1/age-of/actions/runs/49118705324: network gate passed 542 common turns, no gather/train orders with pixel clicks, artifact upload failed EACCES. Replaced pixel clicks with CI-only driver and fixed permissions.
- Corrected run https://github.com/jboehm1/age-of/actions/runs/49121914874 (fa81e180cf1fb7d39086f547a96e38cf9968003e): same match 59E61BED67A68548, 143 common turns, both mod headers, identical common commands, one gather + one train replicated. Runtime observed 3x25 HP -> 4x25 HP; food 300->250; wood stayed 300 at simulation time 27.6s. Runtime gate failed solely on missing observed wood deposit; artifact upload succeeded. Evidence: https://github.com/jboehm1/age-of/actions/runs/49121914874/artifacts/16679846121 (expires 2027-01-12). Do not describe this as full economic/multiplayer pass. No state checksum comparison beyond replay commands.
- The previous loop exited when workers=4, even if wood deposit had not yet happened. At 0.39 wood/s and carry 10, collection alone needs ~25.6 simulated seconds before travel; 27.6s elapsed was insufficient evidence. Patched commits 9bf86eeee3b6523550ad46931e7c06946e466434 and 72b6835a880186a623cecf2f8ecc94a18fb3ab54: wait for both replay and runtime gates, 240 polling attempts x2s, 100 GUI samples. New result not yet verified when writing; check latest run and update STATUS.md. If still failing, inspect worker orders, carrying/position/resource state and dropoff availability via actual R28 API, not guesses or artificially credited resources.
- Latest confirmed prior Python CI 19 tests: https://github.com/jboehm1/age-of/actions/runs/49118806077 ; additional runtime test files may be present, rerun and record current counts.
- Artifact contents include host/guest replay, engine stdout, state logs, PNGs, playtest.json/runtime.json, CI instrumentation hashes, generated mod manifest, packages.txt, commit. For Linux logs look under XDG_STATE_HOME/0ad/log (R28), not just .config. Example verification:
```bash
python tools/check_playtest.py evidence-mp/host-replay.txt evidence-mp/guest-replay.txt
python tools/check_runtime.py evidence-mp/host-engine.log
```
Inspect PNGs from actual game and keep links, do not generate fake screenshots or treat a menu as gameplay proof.

## 6. Next implementation order
1. Inspect latest corrected playtest workflow. Fix only remaining runtime failure; validate gather/deposit and training. Add regression cases and record actual results.
2. Build four ages, construction/tech prerequisites and economy from GAMEPLAY.md and REFERENCE_DATA.md. Use actual upstream templates/components and measured tests, not a parallel engine. Starting resource, pop cap and game speed remain upstream defaults (300, 300, 1x observed).
3. Reuse compatible licensed medieval assets and preserve simple readable RTS UX. Audit licenses. Test native Mac/Windows private remote match and browser approach per DISTRIBUTION.md. No paid hosting approved.
4. Evaluate weighted RELEASE_GATES.md (90% plus mandatory gates). Current prototype is NOT close to release. Update root STATUS.md after every meaningful iteration. Maintain small commits, do not overwrite other agents' changes, retain failed evidence. No autonomous work persists merely because a chat ended.
