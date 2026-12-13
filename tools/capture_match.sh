#!/usr/bin/env bash
# Real framebuffer capture; not a screenshot generator/mockup.
set -euo pipefail
mkdir -p /evidence
cd /src
public=/usr/share/games/0ad/mods/public
test -f "$public/mod.json"
cp "$public/mod.json" /evidence/upstream-mod.json
# Build the actual mod using installed data. Capture failures separately.
python3 tools/build_mod.py --public "$public" --output "$XDG_DATA_HOME/0ad/mods/ironwood" 2>&1 | tee /evidence/generator.log
cp "$XDG_DATA_HOME/0ad/mods/ironwood/ironwood-build.json" /evidence/
export SDL_AUDIODRIVER=dummy
xvfb-run -a -s '-screen 0 1280x720x24 +extension GLX' bash -c '
set -euo pipefail
glxinfo -B > /evidence/glx.txt 2>&1 || true
/usr/games/0ad -mod=mod -mod=public -mod=ironwood -autostart=random/alpine_lakes -autostart-seed=42 -autostart-aiseed=42 -autostart-players=2 -autostart-civ=1:gaul -autostart-civ=2:gaul -autostart-ai=2:petra -autostart-size=192 -nosound -xres=1280 -yres=720 > /evidence/engine.log 2>&1 &
pid=$!
cleanup() {
  kill "$pid" 2>/dev/null || true
  wait "$pid" 2>/dev/null || true
  find "$HOME/.config/0ad" -type f \( -name "*log*.html" -o -name "*log*.txt" \) -exec cp {} /evidence/ \; 2>/dev/null || true
  find "$HOME/.local/share/0ad" -type f -name commands.txt -exec cp {} /evidence/replay-commands.txt \; 2>/dev/null || true
}
trap cleanup EXIT
for n in 1 2 3; do
  sleep 25
  kill -0 "$pid" || { echo "Engine exited before capture"; cat /evidence/engine.log; exit 1; }
  import -window root "/evidence/frame-$n.png"
done
find "$HOME/.local/share/0ad" -name commands.txt -print > /evidence/replay-paths.txt
test -s /evidence/replay-paths.txt || { echo "No replay found: cannot certify match started"; exit 1; }
while IFS= read -r replay; do
  if grep -Eq "^turn [1-9][0-9]* " "$replay"; then
    echo "Match advanced beyond turn 0; screenshots still require visual review" > /evidence/match-progress.txt
    exit 0
  fi
done < /evidence/replay-paths.txt
echo "Replay did not establish simulation progress"; exit 1
'
