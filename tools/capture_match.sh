#!/usr/bin/env bash
# Real framebuffer capture; not a screenshot generator/mockup.
set -euo pipefail
mkdir -p /evidence
cd /src
public=/usr/share/games/0ad/mods/public
test -f "$public/mod.json"
cp "$public/mod.json" /evidence/upstream-mod.json
# Build from installed data, then run the same packaged files players receive.
staging=$(mktemp -d)
trap 'rm -rf "$staging"' EXIT
build_args=(--public "$public" --output "$staging/ironwood")
if [[ -n ${IRONWOOD_MEDIEVAL_ART:-} ]]; then
  build_args+=(--medieval-art "$IRONWOOD_MEDIEVAL_ART")
fi
python3 tools/build_mod.py "${build_args[@]}" 2>&1 | tee /evidence/generator.log
cp "$staging/ironwood/ironwood-build.json" /evidence/
commit=$(cat /evidence/git-commit.txt)
python3 tools/package_mod.py --mod "$staging/ironwood" \
  --output "$staging/ironwood-r28-playtest.zip" \
  --notice /usr/share/doc/0ad-data/copyright --commit "$commit"
python3 tools/package_mod.py --mod "$staging/ironwood" \
  --output "$staging/ironwood.pyromod" \
  --notice /usr/share/doc/0ad-data/copyright --commit "$commit"
# Exercise the official installer, not a manually extracted substitute.
export IRONWOOD_INSTALL_PACKAGE="$staging/ironwood.pyromod"
export IRONWOOD_MOD_DIR="$XDG_DATA_HOME/0ad/mods/ironwood"
test ! -e "$IRONWOOD_MOD_DIR"
export SDL_AUDIODRIVER=dummy
xvfb-run -a -s '-screen 0 1280x720x24 +extension GLX' bash -c '
set -euo pipefail
glxinfo -B > /evidence/glx.txt 2>&1 || true
/usr/games/0ad "$IRONWOOD_INSTALL_PACKAGE" -nosound -xres=1280 -yres=720 > /evidence/installer.log 2>&1 &
installer=$!
for n in $(seq 1 90); do
  if test -s "$IRONWOOD_MOD_DIR/mod.json" && test -s "$IRONWOOD_MOD_DIR/ironwood.zip"; then
    break
  fi
  kill -0 "$installer" 2>/dev/null || break
  sleep 1
done
kill "$installer" 2>/dev/null || true
wait "$installer" 2>/dev/null || true
test -s "$IRONWOOD_MOD_DIR/mod.json" && test -s "$IRONWOOD_MOD_DIR/ironwood.zip" || { cat /evidence/installer.log; exit 1; }
cmp "$IRONWOOD_INSTALL_PACKAGE" "$IRONWOOD_MOD_DIR/ironwood.zip"
/usr/games/0ad -mod=mod -mod=public -mod=ironwood -autostart=random/alpine_lakes -autostart-seed=42 -autostart-aiseed=42 -autostart-biome=alpine/late_spring -autostart-players=2 -autostart-civ=1:gaul -autostart-civ=2:gaul -autostart-ai=2:petra -autostart-size=192 -nosound -xres=1280 -yres=720 > /evidence/engine.log 2>&1 &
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
cp "$staging/ironwood-r28-playtest.zip" "$staging/ironwood.pyromod" /evidence/
