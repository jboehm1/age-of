"""Install the experimental Ironwood overlay and launch a locally installed R28."""
import argparse
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

from build_mod import ROOT, build


def default_mods_dir(platform=None, home=None):
    platform = platform or sys.platform
    home = Path(home or Path.home())
    if platform == "darwin":
        return home / "Library/Application Support/0ad/mods"
    if platform == "win32":
        return home / "Documents/My Games/0ad/mods"
    return Path(os.environ.get("XDG_DATA_HOME", home / ".local/share")) / "0ad/mods"


def install_overlay(public, mods_dir, rules):
    """Reuse an identical installation; refuse to overwrite a modified mod."""
    mods_dir = Path(mods_dir)
    mods_dir.mkdir(parents=True, exist_ok=True)
    target = mods_dir / "ironwood"
    if target.is_symlink():
        raise ValueError(f"Refusing a symbolic-link mod directory: {target}")
    with tempfile.TemporaryDirectory(prefix=".ironwood-", dir=mods_dir) as tmp:
        candidate = Path(tmp) / "ironwood"
        paths = build(public, candidate, rules)
        if target.exists():
            if not target.is_dir():
                raise ValueError(f"Not a mod directory: {target}")
            existing = {p.relative_to(target).as_posix() for p in target.rglob("*")
                        if p.is_file() or p.is_symlink()}
            if existing != set(paths) or any(
                (target / p).is_symlink() or (target / p).read_bytes() != (candidate / p).read_bytes()
                for p in paths
            ):
                raise ValueError(f"Existing mod differs; move it aside before installing: {target}")
            return target
        candidate.rename(target)
    return target


def launch_args(engine, mode, name="IronwoodPlayer", address=None, seed=42):
    args = [str(engine), "-mod=mod", "-mod=public", "-mod=ironwood"]
    if mode == "menu":
        return args
    if mode == "join":
        if not address or address.startswith("-") or any(c.isspace() for c in address):
            raise ValueError("Join requires a host address")
        return args + [f"-autostart-client={address}", f"-autostart-playername={name}"]
    if mode not in ("solo", "host"):
        raise ValueError(f"Unknown mode: {mode}")
    if not 0 <= seed <= 2**31 - 1:
        raise ValueError("Seed must be a nonnegative 31-bit integer")
    args += ["-autostart=random/alpine_lakes", f"-autostart-seed={seed}",
             f"-autostart-aiseed={seed}", "-autostart-players=2", "-autostart-size=192",
             "-autostart-civ=1:gaul", "-autostart-civ=2:gaul",
             f"-autostart-playername={name}"]
    if mode == "solo":
        return args + ["-autostart-ai=2:petra"]
    return args + ["-autostart-host", "-autostart-host-players=2"]


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public", type=Path, required=True, help="Official 0 A.D. 0.28.0 public mod directory")
    parser.add_argument("--mods-dir", type=Path, default=default_mods_dir())
    parser.add_argument("--engine", type=Path, help="Actual 0 A.D. executable; required unless install-only")
    parser.add_argument("--mode", choices=["menu", "solo", "host", "join"], default="menu")
    parser.add_argument("--name", default="IronwoodPlayer")
    parser.add_argument("--address")
    parser.add_argument("--seed", type=int, default=42)
    parser.add_argument("--install-only", action="store_true")
    args = parser.parse_args()
    try:
        if not args.install_only:
            if not args.engine or not args.engine.is_file():
                raise ValueError("Provide the installed executable with --engine, or use --install-only")
            command = launch_args(args.engine.resolve(), args.mode, args.name, args.address, args.seed)
        rules = json.loads((ROOT / "rules/first_slice.json").read_bytes())
        target = install_overlay(args.public, args.mods_dir, rules)
        print(f"Installed/verified: {target}", flush=True)
        if args.install_only:
            print("Enable Ironwood after public in 0 A.D. Mod Selection.")
            return
        print("Launching local R28. If using a custom mods directory, configure the engine to read it.", flush=True)
        returncode = subprocess.call(command)
        if returncode:
            raise SystemExit(returncode)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, f"Cannot launch Ironwood: {exc}\n")


if __name__ == "__main__":
    main()
