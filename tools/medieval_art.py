"""Fetch and apply the pinned medieval building assets for an Ironwood build."""

import argparse
from concurrent.futures import ThreadPoolExecutor
import hashlib
import json
from pathlib import Path
import tempfile
from urllib.request import urlopen
import xml.etree.ElementTree as ET


MANIFEST_PATH = Path(__file__).resolve().parents[1] / "rules" / "medieval_art.json"
UPSTREAM_LICENSE = "art/license.txt"


def verified(data, expected, path):
    if hashlib.sha256(data).hexdigest() != expected:
        raise ValueError(f"Millennium A.D. checksum mismatch: {path}")
    return data


def fetch(destination):
    manifest = json.loads(MANIFEST_PATH.read_bytes())
    origin = manifest["source"].replace("https://github.com/", "https://raw.githubusercontent.com/", 1)
    base = f"{origin}/{manifest['commit']}"
    destination.parent.mkdir(parents=True, exist_ok=True)
    if destination.exists():
        raise ValueError(f"Millennium A.D. destination already exists: {destination}")

    with tempfile.TemporaryDirectory(dir=destination.parent) as tmp:
        staging = Path(tmp) / "medieval-art"

        def download(item):
            path, expected = item
            target = staging / path
            target.parent.mkdir(parents=True, exist_ok=True)
            with urlopen(f"{base}/{path}", timeout=60) as response:
                target.write_bytes(verified(response.read(), expected, path))

        with ThreadPoolExecutor(max_workers=4) as pool:
            list(pool.map(download, manifest["files"].items()))
        staging.rename(destination)


def add_medieval_art(directory, read_public, files):
    """Apply verified assets and actor selections after all simulation overlays."""
    directory = Path(directory)
    manifest_bytes = MANIFEST_PATH.read_bytes()
    manifest = json.loads(manifest_bytes)
    art = {
        path: verified((directory / path).read_bytes(), digest, path)
        for path, digest in manifest["files"].items()
    }
    art["millenniumad-art-license.txt"] = art.pop(UPSTREAM_LICENSE)

    for building, actor in manifest["structures"].items():
        path = f"simulation/templates/structures/gaul/{building}.xml"
        tree = ET.fromstring(files[path] if path in files else read_public(path))
        selection = tree.find("VisualActor/Actor")
        if selection is None:
            raise ValueError(f"Expected a visual actor in {path}")
        selection.text = actor
        ET.indent(tree)
        art[path] = ET.tostring(tree, encoding="utf-8", xml_declaration=True) + b"\n"

    metadata = json.loads(files["mod.json"])
    metadata["version"] += ".1"
    metadata["label"] = "Ironwood Realms - medieval buildings preview"
    art["mod.json"] = (json.dumps(metadata, indent=2, sort_keys=True) + "\n").encode()
    art["ironwood-medieval-art.json"] = manifest_bytes
    art["ironwood-medieval-attribution.txt"] = (
        f"Millennium A.D. building art by {manifest['attribution']}.\n"
        f"Source: {manifest['source']}/tree/{manifest['commit']}\n"
        "License: https://creativecommons.org/licenses/by-sa/3.0/\n"
        "Project community: https://wildfiregames.com/\n"
        "Meshes, textures and actors are unchanged. Ironwood selects them in its\n"
        "local Gaul templates and uses unmodified R28 materials and props.\n"
        "See millenniumad-art-license.txt for upstream notices, including textures\n"
        "derived from CGTextures, and ironwood-medieval-art.json for file hashes.\n"
    ).encode()
    files.update(art)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    try:
        fetch(args.destination)
    except (OSError, ValueError) as exc:
        parser.exit(1, f"Could not fetch Millennium A.D. art: {exc}\n")


if __name__ == "__main__":
    main()
