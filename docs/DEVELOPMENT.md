# First slice — developer setup (experimental)
Python 3.10+ and a local official 0 A.D. 0.28.0 installation: https://play0ad.com/download/ . No original AoE CD needed. No engine build from source needed for this spike. Not a standalone Ironwood game yet.

Clone:
    git clone -b feat/pyrogenesis-first-slice https://github.com/jboehm1/age-of.git
    cd age-of
    python -m unittest discover -s tests -v

Find the installed public mod directory (contains mod.json and public.zip, or unpacked simulation files). Paths vary by installation. On Mac inspect 0 A.D. app bundle Contents; on Windows inspect the installation data/mods/public folder. Do not select user mods folder as the source. Generate:
    python tools/build_mod.py --public "/actual/path/to/mods/public"

On Windows use py -3 instead of python if required. Output build/ironwood. Never overwrite an existing output; move it aside or choose --output for a new folder. Generated files ignored by git. Preserve ironwood-build.json as evidence. Verify upstream licenses before sharing generated mod.

Install for local testing: copy the entire generated ironwood folder into the user mods directory (Mac ~/Library/Application Support/0ad/mods; Windows Documents/My Games/0ad/mods; Linux ~/.local/share/0ad/mods — confirm actual engine paths). Activate after public in Settings > Mod Selection and restart. Alternative command line from actual executable: pyrogenesis -mod=mod -mod=public -mod=ironwood. If schema or dependency failure occurs, save logs and stop rather than disabling checks.

## Manual smoke checklist (not yet executed)
- Baseline unmodified R28 starts.
- Mod appears in selection; loads without errors.
- Start random land map, choose Gauls; check opening roster (3 civilians, 1 cavalry, 1 civic centre), confirm worker 25 HP, 50 food and expected train time. If map ignores roster, log it.
- Collect wood, food, stone, metal; measure raw rates and carry/dropoff. Compare rules and note modifiers.
- Start a second client on another machine, same exact engine and generated mod; compare SHA256 metadata; host/join LAN first. Test private internet only after LAN success.
- Save actual game screenshots + logs + OS + mod commit + map/seed. No generated mockups.
- To disable, deactivate Ironwood in mod selection and restart. Source game installation is not changed.

Next: validate actual R28, add automated engine smoke and four-age design after engine gate. See SPIKE_RESULTS.md and ROADMAP.md.

## Cloud engine and screenshots
See [successful run 49109211603](https://github.com/jboehm1/age-of/actions/runs/49109211603) and its [evidence ZIP](https://github.com/jboehm1/age-of/actions/runs/49109211603/artifacts/16674805217). On Linux with Docker, reproduce from the repository root:

    mkdir -p evidence
    git rev-parse HEAD > evidence/git-commit.txt
    docker run --rm -v "$PWD:/src:ro" -v "$PWD/evidence:/evidence" debian:13 bash /src/tools/engine_smoke.sh

The screenshot workflow is triggered by relevant pushes on the active branch. It downloads upstream Debian packages; no game data is committed. Download the run's engine-screenshot-evidence ZIP and run python tools/check_evidence.py <artifact.zip>. Visual inspection is still mandatory. Art is upstream 0 A.D.; screenshots certify a running match, not finished visual/gameplay parity. See STATUS.md for current evidence.
