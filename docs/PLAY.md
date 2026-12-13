# Play the experimental native mod

This development playtest requires 0 A.D. 0.28.0. Install the upstream game from [the official download page](https://play0ad.com/download/). Building from source also requires Python 3.10+.

## Install the downloadable playtest

1. Open a successful [Real engine screenshots run](https://github.com/jboehm1/age-of/actions/workflows/engine-screenshot.yml) on the implementation branch and download the `ironwood-r28-playtest` artifact.
2. Open the artifact and extract its inner `ironwood-r28-playtest.zip`. Follow `PLAY.txt` to place the `ironwood` folder in your 0 A.D. mods directory and enable it.
3. Use the same artifact on both computers for a private match. The artifact includes the generated build manifest and upstream copyright notice.

The workflow runs the extracted overlay on Linux. See [STATUS.md](../STATUS.md) for native platform evidence and the latest verified run.

## Obtain the source implementation
    git clone -b feat/pyrogenesis-first-slice https://github.com/jboehm1/age-of.git
    cd age-of

Find the installed public mod directory containing mod.json and public.zip, and the installed engine executable. On macOS inspect the app bundle Contents; on Windows inspect the game installation. Linux Debian commonly uses /usr/share/games/0ad/mods/public and /usr/games/0ad. Exact Mac and Windows paths vary.

## Install only
    python tools/play.py --public "/actual/path/to/mods/public" --install-only

The script generates a small overlay in your user 0ad/mods/ironwood folder. Identical installations are reused; differing installations are rejected rather than overwritten. Set --mods-dir if your user data is redirected, and ensure the engine reads that directory. Enable Ironwood in Mod Selection after public, then restart. On Windows python may be py -3.

## Launch a solo game
    python tools/play.py --public "/actual/path/to/mods/public" --engine "/actual/path/to/executable" --mode solo

## Private two-player game (experimental)
Each player needs the same upstream release and this exact code/rules. Compare the output manifest ironwood-build.json. Launch normally and use Multiplayer > Host / Join by IP, or the experimental autostart flags:
    python tools/play.py --public "/actual/path/to/mods/public" --engine "/actual/path/to/executable" --mode host --name Host
    python tools/play.py --public "/actual/path/to/mods/public" --engine "/actual/path/to/executable" --mode join --name Guest --address 192.168.1.10

Replace the address with the actual host's LAN/private-VPN address. No public game service or paid hosting is deployed. Prefer a trusted LAN/private VPN; don't expose arbitrary ports publicly. The automated test uses loopback, not WAN. Native macOS/Windows gameplay is not certified merely because Python tests pass. See STATUS.md for observed results. Existing 0 A.D. UI, art, gameplay systems and default settings remain; the prototype adjusts one faction's opening and worker parameters. The full four ages and medieval art conversion are still open.

## Uninstall
Deactivate Ironwood in the game's mod selection and restart. Optionally remove only your user ironwood mod folder. No base installation files are changed.
