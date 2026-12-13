# Visual production and UX
Target: detailed medieval RTS readability, isometric-style view, realistic material textures, distinct silhouettes and age-dependent architecture. Do not copy AoE II exact sprites, UI ornament, music, icons, logos or campaigns. Use visual reference privately and create original expression. 0 A.D. is 3D; use constrained orthographic or long-lens camera, fixed azimuth/elevation (start 45°/35° and tune), restrained zoom, shadows/contact AO, terrain blending, muted grass/dirt/stone and recognizable team colors. If OpenRA fallback, render original 3D assets to 2D sprites.

## Reuse pipeline
- Existing 0 A.D. art/actors, animation rigs, terrain and props (CC BY-SA per project, inspect each asset); Millennium A.D. medieval sets, audit provenance/compatibility.
- https://www.blender.org/ : model/rig/material/LOD edits, batch render with Python. Use existing rig and animation retargeting, not frame-by-frame drawing.
- https://polyhaven.com/ and https://ambientcg.com/ : CC0 materials/HDRIs, verify asset pages.
- https://opengameart.org/ : per-item license, medieval sprites/terrain/icons/audio; reject unclear uploads.
- https://kenney.nl/assets : mostly CC0 packs, useful for prototypes/icons, not automatically matching realistic art.
- https://quaternius.com/ : candidate free 3D rigs/medieval packs; audit specific license and style.
- https://www.mixamo.com/ : animation candidate, check Adobe terms; no raw redistribution unless authorized; not default for GPL/CC BY-SA project.
- https://www.freesound.org/ : per-item audio license; prefer CC0, document attribution.
- https://www.mapeditor.org/ : Tiled for 2D fallback; inherit Atlas map editor if Pyrogenesis.
- https://www.texturepacker.com/ or open source atlas tooling: pack only licensed sprites; Blender batch render + Python/Pillow for 8 directions, idle/walk/attack/work/death, pivots, shadows, team mask, atlas metadata. 3D path avoids directional sprite generation altogether.
- AI concept/texture generation optional, check usage terms and provenance; do not mistake concept art for actual game screenshot.

Asset manifest mandatory: path, source URL, author, license/SPDX where possible, version/hash, modifications, attribution, redistribution permitted, dependency. Keep raw/source assets outside git if huge or proprietary. Git LFS/release bundles for licensed large assets. No original Microsoft resources in repo. Prefer coherent medieval sets over random packs.

## Medieval building preview

Ironwood can build an optional preview with the Millennium A.D. Carolingian civic centre and storehouse and Anglo-Saxon houses. Their actors, meshes and textures come from Millennium A.D. v0.28.5 at commit `91636b405ee8d0088ec3a34fba6074dbd5c9d0f3`. The 22 pinned source files total 15.7 MB. The generated overlay includes the upstream CC BY-SA 3.0 notice, credits and SHA-256 manifest. The model, texture and actor files retain their upstream bytes and use materials and props already supplied by 0 A.D. R28. [Source art license](https://github.com/0ADMods/millenniumad/blob/91636b405ee8d0088ec3a34fba6074dbd5c9d0f3/art/license.txt)

```bash
python3 tools/medieval_art.py /tmp/ironwood-medieval-art
python3 tools/build_mod.py --public /usr/share/games/0ad/mods/public \
  --medieval-art /tmp/ironwood-medieval-art --output build/medieval/ironwood
```

The engine screenshot workflow builds baseline and medieval packages in separate jobs. The medieval variant appends `.1` to its mod version. Use the same package on all multiplayer clients. Check building boundaries, team colour, readability and destruction effects in game before expanding the asset set. Units, terrain and the HUD still use the base presentation.

## UX storyboard
S01 main menu: Play single player, Multiplayer, Scenario editor, Options, Quit; clear version and mod ID.
S02 lobby: slots/teams/colors/civ/map/speed/pop/AI; ready status and connection; settings summary.
S03 loading: seed, players, tips, loading/error states.
S04 Dark: top compact resources/pop/time/age; minimap bottom; selection details/command grid; village and scout; clear fog.
S05 Feudal: architecture change, farms, barracks/range/stable, tech queues, skirmish; HP/team color clear.
S06 Castle: walls/gates/castle, siege, cavalry, monks, multi-TC, formations and projectiles.
S07 Imperial: large armies, naval sample, wonder, layered battle; readable at normal zoom.
S08 victory/defeat: statistics, timeline, replay, rematch. Separate spectator/reconnect/options screens.
HUD original layout/art while preserving functional access. 16:9 and 16:10, 1280x720 minimum, 1920x1080 baseline, Retina scale, keyboard remap, colorblind palette, sound sliders, UI scale.

## Evidence gate
Capture from running game, not generated concept art: S01/S02/S04/S05/S06/S07/S08 at 1920x1080, normal zoom and one close-up; additionally 2-client multiplayer screenshot with visible distinct players, debug overlays off, save exact engine/mod commit, OS, map seed, settings, FPS and capture command. Store licensed own-game captures in docs/screenshots/ with metadata or release assets. Compare privately with original reference same camera composition: terrain, density, scale, silhouettes, animation, lighting, HUD readability. Record shortcomings. A polished mockup cannot satisfy gate.

## Owner clarification: classic simplicity is mandatory (2026-12-13)
The target is the readability and restrained presentation of classic Age of Empires II, especially the original game rather than an elaborate modern 3D spectacle. A 3D engine is an implementation detail, not permission to change the visual style. Lock the default view to a stable, near-orthographic isometric-style camera; tune pitch, yaw, scale and zoom by comparing real captures. Buildings/units must read clearly at standard play zoom. Prefer modest medieval silhouettes, coherent earthy grass/wood/stone, unobtrusive shadows, clear team colours, no oversized units or effects. Keep resource strip and bottom command/selection/minimap area compact; no persistent floating panels, modern glass UI, excessive labels, bloom, depth-of-field or cinematic camera movement. Make optional effects and enhanced features unobtrusive. Prioritize a visually uncluttered opening village, midgame town and readable battle before adding decorative detail. Compare actual engine captures at identical zoom/resolution and document gaps. Original game art/UI must not be copied or redistributed without permission. Do not accept current ancient 0 A.D. buildings and HUD as the final aesthetic.

## Performance-over-2D clarification
Owner accepts richer existing 3D assets if they do not impose an excessive computational load. Classic simplicity means clear scale, camera, HUD and legibility, not a requirement to use sprites or replace functioning models. Reuse existing licensed 3D art and animations, prioritize medieval setting and gameplay, benchmark actual FPS, frame time, simulation tick budget and memory on Mac/PC; tune shadows, LOD, effects and quality settings based on measurements. No forced 2D conversion solely for appearance.
