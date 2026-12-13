"""Check real-engine combat and unit production from a Combat Trials log."""
import argparse
import json
import math
from pathlib import Path


PREFIX = "IRONWOOD_COMBAT "


def inspect(text):
    rows = {}
    orders = {}
    errors = []
    for line in text.splitlines():
        if PREFIX not in line:
            continue
        try:
            row, _ = json.JSONDecoder().raw_decode(line.split(PREFIX, 1)[1])
            stage = row["stage"]
            if stage == "attack_order":
                orders[row["lane"]] = row
            elif stage == "error":
                errors.append(row["message"])
            else:
                rows[stage] = row
        except (ValueError, KeyError, TypeError):
            errors.append("Malformed combat record")

    def damage_at(stage, opening_hp, expected_damage):
        row = rows.get(stage, {})
        order = orders.get(stage, {})
        return bool(
            row and order and row.get("hp_before") == opening_hp
            and 0 < row.get("hp_after", 0) < opening_hp
            and row.get("target") == order.get("target")
            and row.get("attacker") == order.get("attacker")
            and row.get("time", 0) > order.get("time", 0)
            and math.isclose(opening_hp - row["hp_after"], expected_damage, abs_tol=0.15)
        )

    opening = rows.get("before", {})
    paid = rows.get("guard_paid", {})
    trained = rows.get("guard_trained", {})
    # R28 resistance multiplies each damage type by 0.9**armor before
    # applying the class bonus. Three lanes test the differing modifiers.
    result = {
        "spear_cavalry_counter": damage_at("spear_cavalry", 108, 3 * (3 * 0.9**3 + 5 * 0.9**5)),
        "spear_infantry_normal": damage_at("spear_infantry", 70, 3 * 0.9**3 + 5 * 0.9**3),
        "archer_projectile": damage_at("archer", 74, 9 * 0.9**2),
        "guard_train_cost": bool(opening and paid and opening["food"] - paid["food"] == 45
                                 and opening["metal"] - paid["metal"] == 15),
        "guard_trained": bool(opening and trained.get("hp") == 70 and
                              18000 <= trained["time"] - opening["time"] <= 19500),
        "saw_end": "complete" in rows,
        "errors": errors,
    }
    result["combat_gate"] = not errors and all(value for key, value in result.items() if key != "errors")
    result["observations"] = rows
    result["orders"] = orders
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    result = inspect(args.log.read_text(encoding="utf-8", errors="replace"))
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["combat_gate"] else 1)


if __name__ == "__main__":
    main()
