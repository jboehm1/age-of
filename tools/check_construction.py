"""Validate state evidence from the guest's real construction and production orders."""

import argparse
import json
from pathlib import Path


HOUSE_WOOD = 75
HOUSE_POPULATION = 5
WORKER_FOOD = 50
WORKER_TEMPLATE = "units/gaul/support_civilian"


def inspect(text):
    stages = {}
    errors = []
    for line in text.splitlines():
        if "IRONWOOD_CONSTRUCTION " not in line:
            continue
        payload = line.split("IRONWOOD_CONSTRUCTION ", 1)[1]
        if not payload.startswith("{"):
            errors.append(payload)
            continue
        try:
            row, _ = json.JSONDecoder().raw_decode(payload)
            if row["stage"] in stages:
                raise ValueError(f"duplicate stage {row['stage']}")
            stages[row["stage"]] = row
        except (KeyError, ValueError) as error:
            errors.append(str(error))

    expected = (
        "before", "collision_rejected", "foundation_paid", "foundation_cancelled",
        "foundation_recreated", "single_builder", "builder_stopped", "foundation_paused",
        "multiple_builders", "house_finished", "queue_ordered", "waiting_item_cancelled",
        "queue_refilled", "queue_advanced", "complete",
    )
    missing = [stage for stage in expected if stage not in stages]
    result = {"construction_gate": False, "missing_stages": missing, "errors": errors, "stages": stages}
    if missing or errors:
        return result
    actual = [stages[stage] for stage in expected]
    if list(stages) != list(expected) or any(b["time"] <= a["time"] for a, b in zip(actual, actual[1:])):
        errors.append("Construction stages are out of simulation order")
        return result

    (before, blocked, paid, refunded, recreated, single, stopped, paused, multiple,
     finished, ordered, cancelled, refilled, advanced, complete) = actual

    def house(row):
        return row["houses"][0] if len(row["houses"]) == 1 else {}

    def queue_ids(row):
        return [item["id"] for item in row["queue"]]

    def worker_items(row):
        return all(item["template"] == WORKER_TEMPLATE and item["count"] == 1 for item in row["queue"])

    result["checks"] = {
        "collision_rejected": before["collisionPreviewRejected"] and not blocked["houses"] and
            blocked["wood"] == before["wood"] and blocked["limit"] == before["limit"],
        "unbuilt_foundation_cost_and_refund": house(paid).get("foundation", False) and
            house(paid).get("hp") == 1 and paid["wood"] == before["wood"] - HOUSE_WOOD and
            paid["limit"] == before["limit"] and not refunded["houses"] and
            refunded["wood"] == before["wood"] and refunded["limit"] == before["limit"],
        "foundation_stops_and_resumes_with_multiple_workers": house(recreated).get("foundation", False) and
            house(single).get("builders") == 1 and house(single).get("hp", 0) > 1 and
            house(stopped).get("builders") == house(paused).get("builders") == 0 and
            house(stopped).get("hp") == house(paused).get("hp") and
            house(multiple).get("builders", 0) >= 2 and
            len({house(row).get("id") for row in (recreated, single, stopped, paused, multiple)}) == 1 and
            house(recreated).get("id") != house(paid).get("id"),
        "house_finishes_and_increases_supply": bool(house(finished)) and not house(finished)["foundation"] and
            house(finished)["hp"] == house(finished)["maxHp"] > 1 and
            finished["limit"] == before["limit"] + HOUSE_POPULATION and
            finished["wood"] == before["wood"] - HOUSE_WOOD,
        "queued_workers_pay_cost_but_only_head_progresses": len(ordered["queue"]) == 2 and worker_items(ordered) and
            ordered["queue"][0]["progress"] > 0 and ordered["queue"][1]["progress"] == 0 and
            ordered["food"] == before["food"] - 2 * WORKER_FOOD and
            ordered["pop"] == before["pop"] + 1 and ordered["workers"] == before["workers"],
        "waiting_worker_cancel_refunds_only_its_cost": len(ordered["queue"]) == 2 and
            queue_ids(cancelled) == queue_ids(ordered)[:1] and
            cancelled["food"] == before["food"] - WORKER_FOOD and cancelled["pop"] == before["pop"] + 1,
        "worker_spawns_then_next_item_starts": len(refilled["queue"]) == 2 and len(advanced["queue"]) == 1 and
            worker_items(refilled) and worker_items(advanced) and
            queue_ids(refilled)[:1] == queue_ids(ordered)[:1] and
            queue_ids(refilled)[1] not in queue_ids(ordered) and queue_ids(advanced) == queue_ids(refilled)[1:] and
            advanced["queue"][0]["progress"] > 0 and advanced["workers"] == before["workers"] + 1 and
            advanced["food"] == before["food"] - 2 * WORKER_FOOD and advanced["pop"] == before["pop"] + 2,
        "active_worker_cancel_releases_reserved_slot_and_refunds": not complete["queue"] and
            complete["workers"] == before["workers"] + 1 and complete["pop"] == before["pop"] + 1 and
            complete["food"] == before["food"] - WORKER_FOOD,
    }
    result["construction_gate"] = all(result["checks"].values())
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    result = inspect(args.log.read_text(encoding="utf-8", errors="replace"))
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["construction_gate"] else 1)


if __name__ == "__main__":
    main()
