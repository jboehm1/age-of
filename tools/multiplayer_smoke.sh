#!/usr/bin/env bash
# Runs real graphical R28 clients under separate X servers and user data roots.
set -euo pipefail
cd /src
root="$HOME/ironwood-playtest"
public=/usr/share/games/0ad/mods/public
mkdir -p "$root/host/data/0ad/mods" "$root/guest/data/0ad/mods"
python3 tools/build_mod.py --public "$public" --output "$root/host/data/0ad/mods/ironwood"
# Append a CI-only driver to the installed upstream session script, without
# shipping any upstream source or instrumenting the normal user mod.
python3 - "$public" "$root/host/data/0ad/mods/ironwood" <<'PY'
import hashlib, json, sys, zipfile
from pathlib import Path
public, mod = map(Path, sys.argv[1:])
rel = "gui/session/session.js"
if (public / "public.zip").is_file():
    with zipfile.ZipFile(public / "public.zip") as z:
        original = z.read(rel)
else:
    original = (public / rel).read_bytes()
drivers = {name: Path("/src/tools", name).read_bytes()
           for name in ("ci_session.js", "ci_construction.js")}
driver = b"\n".join(drivers.values())
dest = mod / rel
dest.parent.mkdir(parents=True, exist_ok=True)
dest.write_bytes(original + b"\n" + driver + b"\n")
Path("/evidence/ci-instrumentation.json").write_text(json.dumps({
    "test_only": True, "upstream_session_sha256": hashlib.sha256(original).hexdigest(),
    "driver_sha256": {name: hashlib.sha256(source).hexdigest() for name, source in drivers.items()},
    "instrumented_session_sha256": hashlib.sha256(dest.read_bytes()).hexdigest()
}, indent=2))
PY
cp -a "$root/host/data/0ad/mods/ironwood" "$root/guest/data/0ad/mods/"
cp "$root/host/data/0ad/mods/ironwood/ironwood-build.json" /evidence/
export SDL_AUDIODRIVER=dummy LIBGL_ALWAYS_SOFTWARE=1
pids=()
cleanup() {
  for pid in "${pids[@]}"; do kill "$pid" 2>/dev/null || true; done
  for pid in "${pids[@]}"; do wait "$pid" 2>/dev/null || true; done
  for side in host guest; do
    find "$root/$side/data" -name commands.txt -type f -exec cp {} "/evidence/$side-replay.txt" \; 2>/dev/null || true
    if [ -d "$root/$side/state/0ad" ]; then
      cp -r "$root/$side/state/0ad" "/evidence/$side-state" || true
    fi
  done
}
trap cleanup EXIT
for n in 91 92; do
  Xvfb ":$n" -screen 0 1280x720x24 +extension GLX -nolisten tcp > "/evidence/xvfb-$n.log" 2>&1 &
  pids+=("$!")
  for attempt in $(seq 1 40); do
    DISPLAY=":$n" xdpyinfo >/dev/null 2>&1 && break
    sleep 0.25
  done
  DISPLAY=":$n" xdpyinfo >/dev/null
done
launch() {
  local side="$1" display="$2"
  shift 2
  mkdir -p "$root/$side/config" "$root/$side/cache" "$root/$side/state"
  env DISPLAY="$display" XDG_DATA_HOME="$root/$side/data" XDG_CONFIG_HOME="$root/$side/config" \
    XDG_CACHE_HOME="$root/$side/cache" XDG_STATE_HOME="$root/$side/state" \
    /usr/games/0ad -mod=mod -mod=public -mod=ironwood -nosound -xres=1280 -yres=720 "$@" \
    > "/evidence/$side-engine.log" 2>&1 &
  pids+=("$!")
}
launch host :91 -autostart=random/alpine_lakes -autostart-host -autostart-host-players=2 \
  -autostart-playername=IronwoodHost -autostart-seed=42 -autostart-aiseed=42 -autostart-biome=alpine/late_spring \
  -autostart-players=2 -autostart-civ=1:gaul -autostart-civ=2:gaul -autostart-size=192
sleep 12
launch guest :92 -autostart-client=127.0.0.1 -autostart-playername=IronwoodGuest
find_replay() { find "$root/$1/data" -name commands.txt -type f -print -quit; }
ready=0
for attempt in $(seq 1 90); do
  h="$(find_replay host)"; g="$(find_replay guest)"
  if [ -n "$h" ] && [ -n "$g" ] &&
      grep -Eq '^turn [1-9][0-9]* ' "$h" && grep -Eq '^turn [1-9][0-9]* ' "$g"; then
    ready=1
    break
  fi
  sleep 2
done
if [ "$ready" != 1 ]; then
  for side in host guest; do cat "/evidence/$side-engine.log"; done
  DISPLAY=:91 import -window root /evidence/host-diagnostic.png || true
  DISPLAY=:92 import -window root /evidence/guest-diagnostic.png || true
  exit 1
fi
# The CI-only driver issues ordinary network commands independent of screen
# coordinates; the raw frames still come from the real running renderer.
DISPLAY=:91 import -window root /evidence/host-opening.png
DISPLAY=:92 import -window root /evidence/guest-opening.png
# Wait for synchronized replay hashes and all four observed resource deposits.
check() {
  local ok=0
  python3 tools/check_playtest.py /evidence/host-replay.txt /evidence/guest-replay.txt > /evidence/playtest.json || ok=1
  # Player slots can be assigned independently of the host and guest processes.
  cat /evidence/host-engine.log /evidence/guest-engine.log > /evidence/players-engine.log
  python3 tools/check_runtime.py --full-economy /evidence/players-engine.log > /evidence/runtime.json || ok=1
  python3 tools/check_construction.py /evidence/players-engine.log > /evidence/construction.json || ok=1
  return "$ok"
}
for attempt in $(seq 1 240); do
  cp "$h" /evidence/host-replay.txt
  cp "$g" /evidence/guest-replay.txt
  if check 2>/dev/null; then
    break
  fi
  sleep 2
done
DISPLAY=:91 import -window root /evidence/host-after-orders.png
DISPLAY=:92 import -window root /evidence/guest-after-orders.png
cp "$h" /evidence/host-replay.txt
cp "$g" /evidence/guest-replay.txt
result=0
check || result=$?
cat /evidence/{playtest,runtime,construction}.json
exit "$result"
