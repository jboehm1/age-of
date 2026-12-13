#!/usr/bin/env bash
# Capture engine frames and replay from a test-only gameplay fixture.
set -euo pipefail
cd /src
mode="$1"
case "$mode" in
  progression)
    map=random/alpine_lakes
    biome=(-autostart-biome=alpine/late_spring)
    stages=(age_village age_town age_city age_crown)
    checks=(progression population_cap)
    ;;
  combat)
    map=random/ironwood_combat
    biome=()
    stages=(spear_cavalry spear_infantry archer guard_trained)
    checks=(combat)
    ;;
  *) exit 2 ;;
esac
public=/usr/share/games/0ad/mods/public
overlay="$XDG_DATA_HOME/0ad/mods/ironwood"
python3 tools/build_mod.py --public "$public" --output "$overlay"
cp "$overlay/ironwood-build.json" /evidence/
python3 - "$public" "$overlay" "$mode" <<'PY'
import hashlib
import json
from pathlib import Path
import sys
import zipfile

public, overlay = map(Path, sys.argv[1:3])
mode = sys.argv[3]
instrumented = {}

def install(name, data):
    destination = overlay / name
    destination.parent.mkdir(exist_ok=True, parents=True)
    destination.write_bytes(data)
    instrumented[name] = hashlib.sha256(data).hexdigest()

with zipfile.ZipFile(public / "public.zip") as archive:
    drivers = [Path(f"tools/ci_{mode}.js").read_bytes()]
    if mode == "progression":
        drivers.append(Path("tools/ci_population_cap.js").read_bytes())
        # Configure a rich start with the actual lobby setting. The fixture
        # issues normal orders and leaves costs and timers intact.
        name = "autostart/cmd_line_args.js"
        args = archive.read(name)
        anchor = b"\treturn settings;"
        if args.count(anchor) != 1:
            raise ValueError("Unexpected R28 autostart settings")
        install(name, args.replace(anchor, b"\tsettings.startingResources.setResources(5000);\n" + anchor))
    else:
        for path in sorted(Path("tools/fixtures/combat").glob("ironwood_combat.*")):
            install(f"maps/random/{path.name}", path.read_bytes())
    name = "gui/session/session.js"
    install(name, b"\n".join([archive.read(name), *drivers, b""]))
Path("/evidence/ci-instrumentation.json").write_text(json.dumps({
    "test_only": True, "files_sha256": instrumented
}, indent=2))
PY

export SDL_AUDIODRIVER=dummy LIBGL_ALWAYS_SOFTWARE=1 DISPLAY=:91
Xvfb "$DISPLAY" -screen 0 1280x720x24 +extension GLX -nolisten tcp > /evidence/xvfb.log 2>&1 &
display_pid=$!
game_pid=
cleanup() {
  if [ -n "$game_pid" ]; then
    kill "$game_pid" 2>/dev/null || true
    wait "$game_pid" 2>/dev/null || true
  fi
  kill "$display_pid" 2>/dev/null || true
  find "$XDG_DATA_HOME/0ad" -name commands.txt -type f -exec cp {} /evidence/replay-commands.txt \;
}
trap cleanup EXIT
for attempt in $(seq 1 40); do
  xdpyinfo >/dev/null 2>&1 && break
  sleep 0.25
done
xdpyinfo >/dev/null
glxinfo -B > /evidence/glx.txt 2>&1 || true
/usr/games/0ad -mod=mod -mod=public -mod=ironwood -autostart="$map" \
  -autostart-seed=42 -autostart-aiseed=42 -autostart-players=2 -autostart-civ=1:gaul \
  -autostart-civ=2:gaul -autostart-size=192 "${biome[@]}" -autostart-visibility=revealed -autostart-victory=endless \
  -nosound -xres=1280 -yres=720 > /evidence/engine.log 2>&1 &
game_pid=$!

run_checks() {
  local ok=0
  for check in "${checks[@]}"; do
    python3 "tools/check_$check.py" /evidence/engine.log > "/evidence/$check.json" || ok=1
  done
  return "$ok"
}
# Progression completes three long research queues and construction before the cap test.
# Give slow software-rendered CI enough wall time to observe the final cancellation.
# Do not change simulation timing, assertions, or the combat fixture budget.
attempts=500
if [ "$mode" = progression ]; then
  attempts=750
fi
for attempt in $(seq 1 "$attempts"); do
  kill -0 "$game_pid" || break
  for stage in "${stages[@]}"; do
    if [ ! -f "/evidence/$stage.png" ] && grep -Fq "\"stage\":\"$stage\"" /evidence/engine.log; then
      import -window root "/evidence/$stage.png"
    fi
  done
  if run_checks 2>/dev/null; then
    break
  fi
  sleep 1
done
import -window root /evidence/final.png
result=0
run_checks || result=$?
for check in "${checks[@]}"; do cat "/evidence/$check.json"; done
exit "$result"
