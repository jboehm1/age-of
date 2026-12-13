# Reference calibration protocol
Goal: independently reproduce measurable behavior, not copy proprietary files. Pin one DE build number, platform, mode, map settings and civilization (select generic/no relevant bonus or account for all civ bonuses). Record source/date/license for every value. No DAT/SLP/SMX/DRS dumps or original screenshots committed to public repository unless independently authorized. User-owned local copy may be used for observation and permitted local analysis; verify terms before conversion/import. Do not require original assets for standalone release.

## Sources
- Original manual (historical rules; not authoritative for DE): https://manuals.plus/m/bede02f48ca7b2aae252168379555520636b871dcd6c6fdba8ba2766ea0186e2.pdf
- https://www.ageofempires.com/ (official updates; identify selected build)
- https://hszemi.github.io/aoe2techtree/ (reference tree; check data version)
- https://github.com/HSZemi/aoe2dat (format/extraction research; check license before reuse)
- https://github.com/SFTtech/openage (Genie format documentation/converter, not production gameplay)
- https://zoo.cs.yale.edu/classes/cs538/readings/papers/terrano_1500arch.pdf (original network architecture talk; historical)
- https://aoe2db.com/ (secondary stat cross-check)
- https://github.com/aoerecinfo/aoe2dataset (recorded-match research; verify provenance/terms)
- https://github.com/happyleavesaoc/aoc-mgz (recording parser candidate; check supported DE versions and license)
- https://github.com/Tapsa/genieutils (Genie data tools candidate; verify revision/license)
Sources are leads; do not treat them as downloaded datasets or certified values.

## Initial candidate values, generic units
Use F/W/G/S order; sim seconds, not wall-clock. Verify before promotion. Unit rows [cost, HP, base attack]: villager [50/0/0/0,25,3]; militia [60/0/20/0,40,4]; spear [35/25/0/0,45,3]; archer [0/25/45/0,30,4]; skirmisher [25/35/0/0,30,2]; scout [80/0/0/0,45,3 Dark; age buffs separate]; knight [60/0/75/0,100,10]; cavalier [60/0/75/0,120,12]. Villager production 25 s candidate. Ages Feudal 500F/130s; Castle 800F+200G/160s; Imperial 1000F+800G/190s. Gather per sim minute candidates: berries 18.6, farm 19.2, stone 21.6, gold 22.8, wood 23.4; raw rates exclude walking/bonuses; actual farm throughput more complex. Never infer exact armor, bonuses, speed, reload, carry, build times, standard stock, refund rules from these rows.

## Canonical schema
Every record: id, kind, reference_build, source_url or local observation ID, measured_at, status (unverified/corroborated/measured), units, conditions, uncertainty. Unit: F/W/G/S, HP, armorClasses, attackClasses, range/minRange, reload/windup, projectileSpeed, accuracy, moveSpeed, radius, LOS, trainTime, pop, producer, age, upgrades, abilities. Building: footprint, HP, armor, cost, buildTime, population, dropoff, queue, garrison, attacks. Tech: prerequisites, costs/time/effects/targets/stacking. Civ: bonuses, team bonus, unique units/tech and exclusions. Resource: capacity, gather rate, decay, dropoff, carry, renew/reseed. Map: seed, bounds, terrain/elevation, starting distribution, victory rules. No null-to-zero conversion; unknown explicitly null and blocks relevant parity gate.

## Experiments
1. Clean scenario, no bonuses/tech, one unit/building, flat ground. Record in-game time at start/finish and real time separately; 3 repetitions deterministic, 10+ for randomness. Use fixed seed and save observation metadata.
2. Gather: resource adjacent vs 5/10 tiles away, single/multiple villagers, full/partial carry, task switches, deposit and auto-reassign; log stock/carry timestamps.
3. Build: one/two/three/five workers, interrupted/cancelled/foundation destruction, repair, wall gate, housing/pop cap and queue cancellations.
4. Combat: one attacker vs passive target, armor classes, bonuses, upgrades, min range, misses, projectile delay, target death, slope, splash, stance, conversion, garrison; measure HP after each attack. Compare 1v1 and small mixed groups.
5. Age/tech: costs, required structures, queue interaction, existing units update, unique upgrades and unlocks.
6. Recorded match: compare openings (timestamps, stock, villagers, idle time, age timing), not simply final victory. Use several build orders, maps, factions.
7. Multiplayer replay: identical command stream + seed + ruleset yields identical state at checkpoints across OS, or authoritative snapshots match server; store hash and mismatch log.

## Acceptance thresholds (project targets, not claims about original)
Exact integer costs/HP/attack/armor/prereqs where measured. Deterministic production/research timing within one simulation tick or 1%, whichever larger. Raw gathering and movement within 3%; effective gather on fixed geometry within 5%; deterministic combat exact HP per hit, stochastic distribution within sampling uncertainty. Typical opening age timing within 5% simulated time. Classic/Enhanced normalized trajectories identical except enabled QoL. Each missing measurement is an explicit issue. Publish original independent fixture data, not extracted copyrighted data wholesale.
