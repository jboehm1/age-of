"""Generate a local 0 A.D. balance overlay; no upstream data shipped in git."""
import argparse
import hashlib
import json
from pathlib import Path
import tempfile
import xml.etree.ElementTree as ET
import zipfile

if __package__:
    from .match_settings import generate_match_settings
    from .medieval_art import add_medieval_art
    from .military import generate_military
    from .progression import add_progression
else:
    from match_settings import generate_match_settings
    from medieval_art import add_medieval_art
    from military import generate_military
    from progression import add_progression

ROOT = Path(__file__).resolve().parents[1]


def canonical_json(value):
    return (json.dumps(value, indent=2, sort_keys=True) + "\n").encode()


def load_rules():
    opening = json.loads((ROOT / "rules/first_slice.json").read_bytes())
    opening["progression"] = json.loads((ROOT / "rules/progression.json").read_bytes())
    opening["military"] = json.loads((ROOT / "rules/military.json").read_bytes())
    return opening


def build(public, output, rules, medieval_art=None):
    public, output = Path(public), Path(output)
    if output.exists():
        raise ValueError(f"Output already exists: {output}")
    if rules.get("status") != "provisional" or rules.get("engine_version") != "0.28.0":
        raise ValueError("Unsupported ruleset or engine")
    archive_path = public / "public.zip"
    with zipfile.ZipFile(archive_path) if archive_path.is_file() else _Directory(public) as source:
        metadata = json.loads((public / "mod.json").read_bytes())
        if metadata.get("name") != "0ad" or metadata.get("version") != rules["engine_version"]:
            raise ValueError("Expected official 0ad public mod version 0.28.0")
        original = {}

        def read(name):
            value = source.read(name)
            original[name] = hashlib.sha256(value).hexdigest()
            return value

        civ = rules["civilization"]
        if civ != "gaul":
            raise ValueError("First slice supports gaul only")
        civ_path = f"simulation/data/civs/{civ}.json"
        roster = json.loads(read(civ_path))
        entries = roster["StartEntities"]

        def unique(predicate):
            matches = [e for e in entries if predicate(e["Template"])]
            if len(matches) != 1:
                raise ValueError(f"Expected exactly one matching start entity, got {matches}")
            return matches[0]

        worker = unique(lambda p: p.startswith(f"units/{civ}/") and ("support_female_citizen" in p or "support_civilian" in p))
        scout = unique(lambda p: p.startswith(f"units/{civ}/cavalry_"))
        centre = unique(lambda p: p == f"structures/{civ}/civil_centre")
        roster["StartEntities"] = [dict(centre, Count=rules["start"]["centres"]), dict(worker, Count=rules["start"]["workers"]), dict(scout, Count=rules["start"]["scouts"])]
        worker_path = f"simulation/templates/{worker['Template']}.xml"
        tree = ET.fromstring(read(worker_path))
        if tree.tag != "Entity" or not tree.get("parent"):
            raise ValueError("Unexpected worker template structure")

        def set_value(path, value):
            node = tree
            for part in path.split("/"):
                child = node.find(part)
                if child is None:
                    child = ET.SubElement(node, part)
                if "disable" in child.attrib or "replace" in child.attrib:
                    raise ValueError(f"Unsupported template override: {path}")
                node = child
            node.attrib.pop("op", None)
            node.text = str(value)

        w = rules["worker"]
        for resource in ("food", "wood", "stone", "metal"):
            set_value(f"Cost/Resources/{resource}", w["food"] if resource == "food" else 0)
            set_value(f"ResourceGatherer/Capacities/{resource}", w["carry"])
        set_value("Cost/BuildTime", w["train_seconds"])
        set_value("Cost/Population", w["population"])
        set_value("Health/Max", w["hitpoints"])
        set_value("ResourceGatherer/BaseSpeed", 1)
        for subtype, rate in sorted(w["gather_per_minute"].items()):
            set_value(f"ResourceGatherer/Rates/{subtype}", format(rate / 60, ".8g"))
        ET.indent(tree)
        files = {
            civ_path: canonical_json(roster),
            worker_path: ET.tostring(tree, encoding="utf-8", xml_declaration=True) + b"\n",
            "mod.json": canonical_json({"name": "ironwood", "version": rules["mod_version"], "label": "Ironwood Realms - experimental slice", "description": "Original four-age settlement progression and provisional Gaul balance.", "dependencies": ["0ad=0.28.0"]}),
        }
        if progression := rules.get("progression"):
            add_progression(progression, civ, read, canonical_json, files)
            files.update(generate_match_settings(read))
        if military := rules.get("military"):
            files.update(generate_military(read, files, civ, military))
        if medieval_art is not None:
            add_medieval_art(medieval_art, read, files)
        files["ironwood-build.json"] = canonical_json({"rules_sha256": hashlib.sha256(canonical_json(rules)).hexdigest(), "source_sha256": original, "output_sha256": {k: hashlib.sha256(v).hexdigest() for k, v in files.items()}})
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.TemporaryDirectory(dir=output.parent) as tmp:
        staging = Path(tmp) / "ironwood"
        for name, data in files.items():
            dest = staging / name
            dest.parent.mkdir(parents=True, exist_ok=True)
            dest.write_bytes(data)
        staging.rename(output)
    return sorted(files)


class _Directory:
    def __init__(self, path): self.path = path
    def __enter__(self): return self
    def __exit__(self, *args): return False
    def read(self, name): return (self.path / name).read_bytes()


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--public", required=True, type=Path, help="Installed 0 A.D. public mod directory containing mod.json and public.zip or unpacked files")
    parser.add_argument("--output", type=Path, default=ROOT / "build" / "ironwood")
    parser.add_argument("--medieval-art", type=Path, help="Verified Millennium A.D. preview assets")
    args = parser.parse_args()
    try:
        for name in build(args.public, args.output, load_rules(), args.medieval_art):
            print(name)
    except (OSError, ValueError, KeyError, ET.ParseError, zipfile.BadZipFile) as exc:
        parser.exit(1, f"Build failed: {exc}\n")


if __name__ == "__main__":
    main()
