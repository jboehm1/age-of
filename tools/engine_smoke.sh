#!/usr/bin/env bash
# Run inside Debian trixie container as root to provision a non-root game user.
set -euo pipefail
export DEBIAN_FRONTEND=noninteractive
mkdir -p /evidence
echo 'deb http://deb.debian.org/debian trixie-backports main' > /etc/apt/sources.list.d/backports.list
apt-get update -qq
apt-get install -y --no-install-recommends -t trixie-backports 0ad python3 xvfb xauth x11-utils xdotool imagemagick libgl1-mesa-dri mesa-utils fonts-dejavu-core
dpkg-query -W 0ad 0ad-data > /evidence/packages.txt
grep -Eq '^0ad[[:space:]]+0\.28\.0-' /evidence/packages.txt || { echo "Unexpected 0 A.D. version"; exit 1; }
useradd -m -s /bin/bash game
chown game:game /evidence
case "${1:-capture}" in
  capture) script=capture_match.sh ;;
  playtest) script=multiplayer_smoke.sh ;;
  progression|combat) script=run_gameplay.sh ;;
  *) echo "Invalid smoke mode"; exit 2 ;;
esac
trap 'chmod -R a+rX /evidence' EXIT
runuser -u game -- env HOME=/home/game XDG_DATA_HOME=/home/game/.local/share XDG_CONFIG_HOME=/home/game/.config XDG_CACHE_HOME=/home/game/.cache LIBGL_ALWAYS_SOFTWARE=1 bash "/src/tools/$script" "${1:-capture}"
