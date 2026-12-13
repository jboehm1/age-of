"""Assert observed game state, independently of command replay replication."""
import argparse
import json
from pathlib import Path


def inspect(text):
    rows = []
    errors = []
    for line in text.splitlines():
        if "IRONWOOD_CI " not in line:
            continue
        payload = line.split("IRONWOOD_CI ", 1)[1]
        if payload.startswith("{"):
            try:
                row, _ = json.JSONDecoder().raw_decode(payload)
                rows.append(row)
            except ValueError:
                errors.append("Malformed snapshot")
        elif payload.startswith("error"):
            errors.append(payload)
    before = next((r for r in rows if r.get("stage") == "before"), None)
    samples = [r for r in rows if r.get("stage") == "sample"]
    result = {"initial_roster": bool(before and before.get("workers") == 3),
              "initial_worker_hp": bool(before and before.get("hp") == [25, 25, 25]),
              "worker_spawned": bool(before and any(r.get("workers", 0) >= 4 for r in samples)),
              "wood_deposited": bool(before and any(r.get("wood", 0) > before.get("wood", 0) for r in samples)),
              "food_spent": bool(before and any(r.get("food", 1e9) <= before.get("food", 0) - 50 for r in samples)),
              "samples": len(samples), "errors": errors,
              "before": before, "latest": samples[-1] if samples else None}
    result["runtime_gate"] = (all(result[k] for k in ("initial_roster", "initial_worker_hp",
                            "worker_spawned", "wood_deposited", "food_spent")) and not errors)
    other_start = next((r for r in rows if r.get("stage") == "before-other-resources"), None)
    stocks = {"wood": before["wood"]} if before and "wood" in before else {}
    if other_start:
        stocks.update({key: other_start[key] for key in ("food", "stone", "metal")})
    result["resources"] = {}
    for key in ("wood", "food", "stone", "metal"):
        eligible = samples if key == "wood" else [
            r for r in samples if other_start and r["time"] > other_start["time"]
        ]
        load = None
        deposit = None
        previous_stock = stocks.get(key)
        for row in eligible:
            stock = row.get(key)
            if stock is None or previous_stock is None:
                continue
            if load and stock > previous_stock and row["time"] > load["time"]:
                deposit = {"time": row["time"], "stock": stock}
                break
            if not load:
                load = next(({"time": row["time"], **carrying}
                             for carrying in row.get("carrying", [])
                             if carrying["type"] == key and
                             0 < carrying["amount"] <= carrying["max"] == 10), None)
            previous_stock = stock
        result["resources"][key] = {"start_stock": stocks.get(key), "carried": load, "deposited": deposit}
    result["four_resource_gate"] = result["runtime_gate"] and all(
        e["deposited"] for e in result["resources"].values())
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    parser.add_argument("--full-economy", action="store_true", help="Require observed carry and deposit for all four stocks")
    args = parser.parse_args()
    result = inspect(args.log.read_text(encoding="utf-8", errors="replace"))
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["four_resource_gate" if args.full_economy else "runtime_gate"] else 1)


if __name__ == "__main__":
    main()
