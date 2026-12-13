# Engine/reuse survey — 2026-12-13
Decision is conditional, not a completed benchmark. Prioritize adapting a mature RTS rather than building pathfinding/netcode/art from scratch.

**Decision update:** read [REMAKE_SURVEY.md](REMAKE_SURVEY.md) first. OpenAoK is Spike 0 for a user-owned 1999 CD route; Spike A below is the preferred standalone route. The ranking below refers to standalone release candidates.

## Ranked candidates and primary sources
| Candidate | Reusable capabilities | Risk | Decision |
|---|---|---|---|
| [0 A.D. / Pyrogenesis](https://play0ad.com/game-info/project-overview/) | Full RTS; 3D animated models, terrain, economy, AI, formations, map tools, scripting, multiplayer; originally conceived as AoE II mod | Gameplay differs (territory, phases, resource names, citizen soldiers); rendering not identical; GPL code and CC BY-SA art | First spike |
| [Millennium A.D.](https://github.com/0ADMods/millenniumad) | Early medieval factions/art for 0 A.D. | Compatibility/licensing audit, possibly older engine | Asset candidate |
| [Openage](https://github.com/SFTtech/openage) | Direct Genie reimplementation; local original asset conversion; nyan config; C++/Python | README explicitly says gameplay basically nonfunctional; proprietary original assets not distributable | Reference only until runnable complete match |
| [OpenRA](https://www.openra.net/about/) / [SDK](https://github.com/OpenRA/OpenRAModSDK) | 2D/2.5D RTS, deterministic networking, fog, replay, mod SDK, Windows/macOS builds | Individual villagers/dropoff, ages, melee and formations need adaptation; GPLv3+ | Second spike for sprite fidelity |
| [Recoil](https://recoilengine.org/) | RTS-specific Lua API, large armies, used by BAR/Zero-K | macOS support/build distribution must be proven; medieval economy missing | Reserve |
| [Crusade RTS](https://github.com/saman-mb/crusade-rts) | Godot 4.4 isometric terrain/editor, MIT per project | Not complete multiplayer/economy | Evaluate code |
| [AoE-inspired Godot RTS](https://github.com/enrimr/rts-game-godot) | Command bus, seeded RNG, lobby per README | maturity/license and cross-platform behavior unverified | Evaluate if engine fallback |
| [Godot Open RTS](https://github.com/lampe-games/godot-open-rts), [RTS framework](https://github.com/rluders/rts-framework) | Starter logic | completeness uncertain | Supplement |
| [Godot](https://godotengine.org/) | Editor, MIT, cross-platform, 2D/3D | Must supply simulation/economy/RTS network | Fallback only |
| [OpenMW](https://openmw.org/), [ScummVM](https://www.scummvm.org/), [OpenRCT2](https://openrct2.org/) | Proven general classic-game reimplementation pattern: replacement engine and user-owned content where necessary | Not RTS engines | Study architecture, not dependency |

0 A.D. official download https://play0ad.com/download/ lists Release 28 Boiorix (2026-02-18), Windows 10/11, macOS 10.15 Intel/11 Apple silicon, roughly 1.5–1.7 GB download and 4 GB disk. Verify actual installed footprint and current release when starting. Source: https://gitea.wildfiregames.com/0ad/0ad (verify canonical URL). GPL and CC BY-SA overview: https://play0ad.com/game-info/project-overview/. OpenRA SDK explicitly supports .app/Windows installer packaging, GPL-compatible executable mod code. Do not equate public source with permissive assets.

## Spike A — Pyrogenesis (timebox 1–2 focused implementation sessions)
Pin stable engine tag/hash, record dependency licenses. Install Windows x64, macOS Intel/arm64 as available. Start separate mod directory (do not fork engine initially); use XML templates, JS simulation components, GUI, map scripts, actor definitions. Reuse base assets with attribution. Load medieval mod only after version/license check; migrate templates as needed. Implement generic faction: 4 phases, F/W/G/S with local dropoffs, civilian workers, remove territory gate, independent military units, house/TC, farm, barracks, archers and cavalry, original camera style. Start actual two-client match; prove gather/build/train/combat/age; capture actual screenshots. Assess 3D art readability vs AoE II. Check legal mod distribution with upstream base dependency and update process. No proprietary imports.

## Spike B — OpenRA if A fails fidelity or mechanics
Pin SDK release, create independent mod from template; use isometric grid and independently licensed art. Test individual worker gather/carry/dropoff, non-MCV village building, age tech progression, melee/reload, formation navigation, 2-client cross-platform match. Determine how many custom C# traits required. Capture game screenshots. Compare total estimated work to A.

## Gate scorecard
Gameplay fit 30%, existing RTS systems 25%, visual pipeline 20%, cross-platform/network 15%, licensing and packaging 10%. Score each 0–5 with evidence. Mandatory gates: mod builds reproducibly, valid license manifest, actual 2-client match, legal asset provenance, native Mac + PC build route, worker/age proof. If both fail, Godot 4 with reusable RTS modules and deterministic fixed tick. Never maintain three engines in parallel. Do not select solely on visual screenshots. Save results in docs/SPIKE_RESULTS.md and ADR. No final selection claim before tests.

## Architecture after choice
Inherit simulation/network rather than layering custom socket protocol over working engine. Mod isolated from upstream engine; small, documented patches only when necessary. Data-driven templates generated from independently authored reference fixtures; GUI and art separate; test harness uses actual simulation. Pin upstream revisions, reproducible build instructions and version handshake. For deterministic lockstep, hash state at intervals and replay commands; for authoritative alternative validate orders server-side. Never promise reconnect if upstream lacks it: test and document. Private direct-IP/VPN or supported lobby; do not require exposing arbitrary ports without security docs.
