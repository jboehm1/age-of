"""Package a generated Ironwood overlay for installation in 0 A.D. R28."""

import argparse
import hashlib
import json
from pathlib import Path
import zipfile


def package(mod, output, notice, commit):
    manifest_path = mod / "ironwood-build.json"
    manifest = json.loads(manifest_path.read_bytes())
    hashes = manifest["output_sha256"]
    actual = {
        path.relative_to(mod).as_posix()
        for path in mod.rglob("*")
        if path.is_file() or path.is_symlink()
    }
    if actual != set(hashes) | {manifest_path.name}:
        raise ValueError("Overlay files differ from the build manifest")

    files = {f"ironwood/{manifest_path.name}": manifest_path.read_bytes()}
    for name, digest in hashes.items():
        path = mod / name
        if path.is_symlink() or not path.resolve().is_relative_to(mod.resolve()):
            raise ValueError(f"Unexpected overlay path: {name}")
        data = path.read_bytes()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"Overlay file differs from the build manifest: {name}")
        files[f"ironwood/{name}"] = data

    instructions = (
        "Ironwood Realms development playtest\n\n"
        "Install 0 A.D. Release 28 (0.28.0) from https://play0ad.com/download/\n"
        "Close the game. Extract the ironwood folder into your 0 A.D. mods folder.\n"
        "Keep any existing Ironwood installation by moving it outside mods first.\n"
        "  Windows: Documents\\My Games\\0ad\\mods\n"
        "  macOS: ~/Library/Application Support/0ad/mods\n"
        "  Linux: ~/.local/share/0ad/mods (or under XDG_DATA_HOME)\n\n"
        "Open 0 A.D., choose Settings > Mod Selection, and activate Ironwood after\n"
        "public. Save the configuration and restart from Mod Selection. For a\n"
        "private multiplayer match, use this same build on both computers.\n\n"
        "The archive requires the separate engine installation. It includes a\n"
        "development overlay derived from the Wildfire Games 0 A.D. R28 public\n"
        "mod. The adapted 0 A.D. game data is available under CC BY-SA 3.0.\n"
        "Ironwood changes are in the extracted source-format files.\n"
        "See 0ad-data-copyright.txt for upstream licensing and contributors.\n"
        "Upstream: https://gitea.wildfiregames.com/0ad/0ad\n"
        f"Generator and rules: https://github.com/jboehm1/age-of/tree/{commit}\n"
    )
    files["PLAY.txt"] = instructions.encode()
    files["0ad-data-copyright.txt"] = notice.read_bytes()

    # Pyrogenesis installs .pyromod archives with mod.json at the archive root.
    # Keep the manual ZIP option for users with existing installations.
    if output.suffix == ".pyromod":
        files = {name.removeprefix("ironwood/"): data for name, data in files.items()}

    # ZIP records use a fixed timestamp and file mode across checkouts.
    with zipfile.ZipFile(output, "x") as archive:
        for name, data in sorted(files.items()):
            entry = zipfile.ZipInfo(name)
            entry.create_system = 3
            entry.external_attr = 0o100644 << 16
            archive.writestr(entry, data, compress_type=zipfile.ZIP_DEFLATED)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--mod", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--notice", type=Path, required=True)
    parser.add_argument("--commit", required=True)
    args = parser.parse_args()
    try:
        package(args.mod, args.output, args.notice, args.commit)
    except (OSError, ValueError, KeyError) as exc:
        parser.exit(1, f"Could not package Ironwood: {exc}\n")


if __name__ == "__main__":
    main()
