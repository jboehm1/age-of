# Age-of — Ironwood Realms (working title)

Original medieval RTS inspired by classic Age of Empires II gameplay; Windows/macOS multiplayer with friends, modestly faster pacing and optional QoL. A development project with a verified native engine prototype; not a finished game.

## Current work
[STATUS.md](STATUS.md) — current evidence, active branch, blockers and next actions. [Draft PR #1](https://github.com/jboehm1/age-of/pull/1) contains the implementation and real-engine screenshot workflow.

## Developer quick start
Read [ENVIRONMENT.md](docs/ENVIRONMENT.md) for the actual engine runtime, Docker commands, CI, artifact retrieval and handoff. See [STATUS.md](STATUS.md) for the latest verified state.

## Read in order
1. [Gameplay specification](docs/GAMEPLAY.md) — normative rules and acceptance targets.
2. [Engine and reuse research](docs/ENGINE_DECISION.md) — conditional engine selection: OpenAoK or 0 A.D.; OpenRA/Godot fallback.
3. [Reference data and calibration](docs/REFERENCE_DATA.md) — reproduce measurable mechanics without copying proprietary assets.
4. [Art and UX](docs/ART_UX.md) — production pipeline and actual screenshots required.
5. [Implementation roadmap and test gates](docs/ROADMAP.md).
6. [Direct remake survey and updated engine priority](docs/REMAKE_SURVEY.md).
7. [Agent instructions](AGENTS.md) — handoff for a coding agent.

Baseline: Age of Empires II: Definitive Edition standard Random Map, generic civilization, pinned build still to be selected; the 1999 release is historical reference only. Classic mode 1.7x and Enhanced mode 2.0x (17.65% faster), pending baseline measurement. No original Microsoft assets or data dumps in this public repo. Existing experimental browser alphas are not the chosen production engine.

## Development status
First experimental Pyrogenesis slice: [setup and smoke checklist](docs/DEVELOPMENT.md), [spike evidence and limitations](docs/SPIKE_RESULTS.md), [rules](rules/first_slice.json). Run `python -m unittest discover -s tests -v`. The actual R28 engine loaded the generated mod and ran a seeded match; three screenshots were verified. Nineteen Python tests passed on Linux, Windows and macOS. Native Mac/Windows gameplay and actual multiplayer acceptance remain open. [Install and play](docs/PLAY.md). Engine selection is conditional, not final.

## Installation and visual direction
See [distribution and browser options](docs/DISTRIBUTION.md) and [classic visual design requirements](docs/ART_UX.md). Current implementation uses the native 0 A.D. engine; browser play of Ironwood is not yet available.
