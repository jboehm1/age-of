#!/usr/bin/env bash
# Runs real graphical R28 clients under separate X servers and user data roots.
set -euo pipefail
cd /src
root="$HOME/ironwood-playtest"
public=/usr/share/games/0ad/mods/public
mkdir -p "$root/host/data/0ad/mods" "$root/guest/data/0ad/mods"
python3 tools/build_mod.py --public "$public" --output "$root/host/data/0ad/mods/ironwood"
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
  -autostart-playername=IronwoodHost -autostart-seed=42 -autostart-aiseed=42 \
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
# Fixed seed/resolution/camera from the earlier verified opening. If the seed
# renders differently, replay assertions fail rather than crediting a click.
DISPLAY=:91 import -window root /evidence/host-opening.png
DISPLAY=:92 import -window root /evidence/guest-opening.png
DISPLAY=:91 xdotool mousemove 461 401 click 1
sleep 2
DISPLAY=:91 import -window root /evidence/host-worker-selected.png
DISPLAY=:91 xdotool mousemove 960 276 click 3
sleep 3
DISPLAY=:91 xdotool mousemove 640 330 click 1
sleep 2
DISPLAY=:91 import -window root /evidence/host-centre-selected.png
DISPLAY=:91 xdotool key z
sleep 3
DISPLAY=:91 import -window root /evidence/host-training.png
# Wait for 130 completed turns after the order, bounded to avoid a stuck job.
for attempt in $(seq 1 100); do
  cp "$h" /evidence/host-replay.txt
  cp "$g" /evidence/guest-replay.txt
  if python3 tools/check_playtest.py /evidence/host-replay.txt /evidence/guest-replay.txt > /evidence/playtest.json 2>/dev/null; then
    break
  fi
  sleep 2
done
DISPLAY=:91 import -window root /evidence/host-after-orders.png
DISPLAY=:92 import -window root /evidence/guest-after-orders.png
cp "$h" /evidence/host-replay.txt
cp "$g" /evidence/guest-replay.txt
python3 tools/check_playtest.py /evidence/host-replay.txt /evidence/guest-replay.txt | tee /evidence/playtest.json
