"""Verify two real engine replays and recorded host orders; no visual claims."""
import argparse
import json
from pathlib import Path


def read_replay(path):
    header = None
    turn = -1
    commands = []
    hashes = {}
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        if line.startswith("start "):
            header = json.loads(line[6:])
        elif line.startswith("turn "):
            turn = int(line.split()[1])
        elif line.startswith("cmd "):
            _, player, payload = line.split(" ", 2)
            commands.append((turn, int(player), json.loads(payload)))
        elif line.startswith(("hash ", "hash-quick ")):
            kind, digest = line.split()
            hashes[turn, kind] = digest
    if not isinstance(header, dict):
        raise ValueError(f"No replay header: {path}")
    return header, turn, commands, hashes


def inspect(host_path, client_path):
    host, ht, hc, hh = read_replay(host_path)
    client, ct, cc, ch = read_replay(client_path)
    def ironwood(header):
        versions = [m.get("version") for m in header.get("mods", [])
                    if isinstance(m, dict) and m.get("name") == "ironwood"]
        return versions[0] if len(versions) == 1 and versions[0] else None

    common_turn = min(ht, ct)
    # A running replay may end in an incomplete turn; compare completed common turns.
    hcommon = [c for c in hc if c[0] < common_turn]
    ccommon = [c for c in cc if c[0] < common_turn]
    host_hashes = {key: value for key, value in hh.items() if key[0] < common_turn}
    guest_hashes = {key: value for key, value in ch.items() if key[0] < common_turn}
    full_hashes = sum(kind == "hash" for _, kind in host_hashes)
    player_data = host.get("settings", {}).get("PlayerData", [])
    human_names = {p.get("Name") for p in player_data if not p.get("AI")}
    gather = [c for c in hcommon if c[1] == 1 and c[2].get("type") == "gather"]
    train = [c for c in hcommon if c[1] == 1 and c[2].get("type") == "train" and
             "support_civilian" in c[2].get("template", "")]
    result = {
        "host_turn": ht, "client_turn": ct, "common_completed_turns": max(0, common_turn),
        "match_id": host.get("matchID"),
        "same_match": bool(host.get("matchID") and host.get("matchID") == client.get("matchID")),
        "same_seed_and_map": host.get("map") == client.get("map") and
            host.get("settings", {}).get("Seed") == client.get("settings", {}).get("Seed") == 42,
        "both_mods": bool(ironwood(host) and ironwood(host) == ironwood(client)),
        "mod_version": ironwood(host),
        "two_named_humans": {"IronwoodHost", "IronwoodGuest"} <= human_names,
        "same_common_commands": hcommon == ccommon,
        "state_hashes_compared": len(host_hashes),
        "full_state_hashes_compared": full_hashes,
        "same_common_state_hashes": bool(full_hashes and host_hashes == guest_hashes),
        "host_gather_orders": len(gather), "host_worker_train_orders": len(train),
        "turns_after_train": common_turn - train[-1][0] if train else 0,
    }
    result["network_gate"] = (result["same_match"] and result["same_seed_and_map"] and
                              result["both_mods"] and result["two_named_humans"] and
                              result["same_common_commands"] and
                              result["same_common_state_hashes"] and common_turn >= 30)
    result["orders_gate"] = (result["network_gate"] and len(gather) >= 1 and
                             len(train) >= 1 and result["turns_after_train"] >= 130)
    # A replay command proves it was issued and replicated, not resource deposit or
    # successful production. Those require state assertions or visual inspection.
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("host")
    parser.add_argument("client")
    args = parser.parse_args()
    result = inspect(args.host, args.client)
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["network_gate"] and result["orders_gate"] else 1)


if __name__ == "__main__":
    main()
