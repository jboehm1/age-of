"""Check GitHub engine evidence without treating PNGs alone as gameplay proof."""
import argparse
import json
import re
import struct
import zipfile
import zlib

HEX = re.compile(r"[0-9a-f]{64}\Z")
EXPECTED = {"mod.json", "simulation/data/civs/gaul.json", "simulation/templates/units/gaul/support_civilian.xml"}


def png_size(data):
    if not data.startswith(b"\x89PNG\r\n\x1a\n"):
        return None
    offset, size, has_data = 8, None, False
    while offset + 12 <= len(data):
        length = struct.unpack_from(">I", data, offset)[0]
        end = offset + 12 + length
        if end > len(data):
            return None
        kind = data[offset + 4:offset + 8]
        payload = data[offset + 8:end - 4]
        crc = struct.unpack_from(">I", data, end - 4)[0]
        if zlib.crc32(kind + payload) != crc:
            return None
        if offset == 8:
            if kind != b"IHDR" or length != 13:
                return None
            size = struct.unpack_from(">II", payload)
        elif kind == b"IDAT" and length:
            has_data = True
        elif kind == b"IEND":
            return size if length == 0 and end == len(data) and has_data and size and all(size) else None
        offset = end
    return None


def inspect_evidence(path):
    with zipfile.ZipFile(path) as z:
        names = set(z.namelist())
        def read(name):
            return z.read(name).decode("utf-8", errors="replace") if name in names else ""
        commit = read("git-commit.txt").strip()
        packages = read("packages.txt")
        manifest = json.loads(read("ironwood-build.json") or "{}")
        hashes = manifest.get("output_sha256", {})
        generator_ok = (EXPECTED <= set(hashes) and all(HEX.fullmatch(v) for v in hashes.values())
                        and bool(HEX.fullmatch(manifest.get("rules_sha256", ""))))
        frames = []
        for name in sorted(names):
            if not re.fullmatch(r"frame-\d+\.png", name):
                continue
            size = png_size(z.read(name))
            if size:
                frames.append({"file": name, "width": size[0], "height": size[1]})
        replay = read("replay-commands.txt")
        turns = [int(x) for x in re.findall(r"^turn (\d+)\s", replay, re.M)]
        start = next((line[6:] for line in replay.splitlines() if line.startswith("start ")), "")
        try:
            header = json.loads(start)
        except (ValueError, TypeError):
            header = {}
        # The exact upstream replay structure needs validation; a named mod in the
        # recorded header is stronger evidence than the launch command alone.
        mod_in_replay = "ironwood" in json.dumps(header).lower()
        engine_log = read("engine.log")
        result = {"commit": commit, "engine_028_installed": bool(re.search(r"^0ad\s+0\.28\.0-", packages, re.M)),
                  "generator_manifest_present": bool(generator_ok), "frames": frames,
                  "max_replay_turn": max(turns, default=0), "ironwood_named_in_replay_header": mod_in_replay,
                  "engine_log_tail": engine_log[-1200:]}
        result["capture_gate"] = (bool(re.fullmatch(r"[0-9a-f]{40}", commit)) and result["engine_028_installed"]
                                  and generator_ok and len(frames) >= 1 and result["max_replay_turn"] > 0
                                  and mod_in_replay)
        result["visual_review_required"] = True
        return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("archive")
    args = parser.parse_args()
    result = inspect_evidence(args.archive)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["capture_gate"] else 1)


if __name__ == "__main__":
    main()
