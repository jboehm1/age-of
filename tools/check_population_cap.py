"""Verify live population blocking, reservation and release at the exact limit."""

import argparse
import json
from pathlib import Path


WORKER_TEMPLATE = "units/gaul/support_civilian"
WORKER_FOOD = 50


def inspect(text):
    rows = [json.JSONDecoder().raw_decode(line.split("IRONWOOD_CAP ", 1)[1])[0]
            for line in text.splitlines() if "IRONWOOD_CAP {" in line]
    stages = [row["stage"] for row in rows]
    expected = ["before", "overflow_blocked", "overflow_cancelled", "cap_reserved", "complete"]
    if stages != expected:
        return {"population_cap_gate": False, "stages": stages, "samples": rows}
    before, overflow, unblocked, reserved, complete = rows
    seats = before["limit"] - before["count"]
    overflow_item = overflow["queue"][0] if len(overflow["queue"]) == 1 else {}
    reserved_item = reserved["queue"][0] if len(reserved["queue"]) == 1 else {}
    checks = {
        "same_limit_no_unexpected_spawns": seats > 0 and all(
            row["limit"] == before["limit"] and row["workers"] == before["workers"] for row in rows
        ),
        "overflow_paid_blocked_and_unstarted": overflow["time"] >= before["time"] + 5000 and
            overflow["count"] == before["count"] and overflow["blocked"] and
            overflow_item.get("unitTemplate") == WORKER_TEMPLATE and overflow_item.get("neededSlots") == 1 and
            overflow_item.get("count") == seats + 1 and overflow_item.get("progress") == 0 and
            overflow["food"] == before["food"] - (seats + 1) * WORKER_FOOD,
        "overflow_cancel_refunds": not unblocked["blocked"] and not unblocked["queue"] and
            unblocked["food"] == before["food"] and unblocked["count"] == before["count"],
        "exact_capacity_reserves": reserved["count"] == before["limit"] and not reserved["blocked"] and
            reserved_item.get("unitTemplate") == WORKER_TEMPLATE and reserved_item.get("neededSlots") == 0 and
            reserved_item.get("count") == seats and reserved_item.get("progress", 0) > 0 and
            reserved["food"] == before["food"] - seats * WORKER_FOOD,
        "exact_capacity_cancel_releases_and_refunds": not complete["blocked"] and not complete["queue"] and
            complete["food"] == before["food"] and complete["count"] == before["count"],
    }
    return {"population_cap_gate": all(checks.values()), "checks": checks, "samples": rows}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    result = inspect(args.log.read_text(encoding="utf-8", errors="replace"))
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["population_cap_gate"] else 1)


if __name__ == "__main__":
    main()
