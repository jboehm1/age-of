"""Check four ages, construction unlocks and a live worker technology in an R28 log."""
import argparse
import json
import math
from pathlib import Path


RULES = Path(__file__).resolve().parents[1] / "rules/progression.json"
MARKER = "IRONWOOD_AGE "


def inspect(text, config):
    phases = config["ages"][1:]
    names = ["age_village", "early_research_rejected"]
    for phase in phases:
        names.extend(f"{stage}_{phase['id']}" for stage in ("ready", "queued", "age"))
    names.extend(("worker_tech_before", "complete"))
    stages = {}
    errors = []
    for line in text.splitlines():
        if MARKER not in line:
            continue
        payload = line.split(MARKER, 1)[1]
        if not payload.startswith("{"):
            errors.append(payload)
            continue
        try:
            row, _ = json.JSONDecoder().raw_decode(payload)
            if row["stage"] in stages:
                raise ValueError(f"duplicate stage {row['stage']}")
            stages[row["stage"]] = row
        except (ValueError, KeyError) as error:
            errors.append(str(error))
    missing = [stage for stage in names if stage not in stages]
    result = {"progression_gate": False, "errors": errors, "missing_stages": missing, "stages": stages}
    if missing or errors:
        return result
    if tuple(stages) != tuple(names) or any(
        stages[b]["time"] < stages[a]["time"] for a, b in zip(names, names[1:])
    ):
        errors.append("Unexpected progression stage order")
        return result

    opening = stages["age_village"]
    early = stages["early_research_rejected"]
    checks = {
        "opening_locks_and_rejected_early_command":
            opening["phase"] == early["phase"] == "village"
            and opening["blocked"] == [True, True, True]
            and opening["stock"] == early["stock"]
            and opening["researched"] == early["researched"],
    }
    prior_phase = "village"
    for age in phases:
        phase = age["id"]
        ready, queued, advanced = (stages[f"{stage}_{phase}"] for stage in ("ready", "queued", "age"))
        expected = age["seconds"] * 1000
        actual = advanced["time"] - ready["time"]
        tech = f"phase_{phase}_gaul"
        checks[f"{phase}_buildings_cost_timing_unlock"] = (
            ready["phase"] == queued["phase"] == prior_phase and advanced["phase"] == phase
            and len(set(ready["prerequisites"])) == len(age["buildings"])
            and ready["tech"] == queued["tech"] == advanced["tech"] == tech
            and tech not in ready["researched"] and tech not in queued["researched"]
            and tech in advanced["researched"] and f"phase_{phase}" in advanced["researched"]
            and ready["beforeUnlock"] is False
            and advanced["canBuild"] is True and ready["unlock"] == advanced["unlock"]
            and all(ready["stock"][resource] - queued["stock"][resource] == age["cost"].get(resource, 0)
                    for resource in ready["stock"])
            and queued["stock"] == advanced["stock"]
            and 0 <= queued["progress"] <= 0.05
            and expected - 5500 <= queued["remaining"] <= expected
            and expected - 1200 <= actual <= expected + 5500
        )
        prior_phase = phase
    before, after = stages["worker_tech_before"], stages["complete"]
    tech = config["technologies"]["sawyers_compact"]
    checks["worker_technology_changes_existing_worker_rate"] = (
        before["phase"] == after["phase"] == "crown"
        and before["tech"] == after["tech"] == "ironwood/sawyers_compact"
        and before["tech"] not in before["researched"] and after["tech"] in after["researched"]
        and after["wonder"] is True
        and all(before["stock"][resource] - after["stock"][resource] == tech["cost"].get(resource, 0)
                for resource in before["stock"])
        and before["rate"] > 0
        and math.isclose(after["rate"] / before["rate"], tech["modifications"][0]["multiply"], rel_tol=0.005)
    )
    result["checks"] = checks
    result["progression_gate"] = all(checks.values())
    return result


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("log", type=Path)
    args = parser.parse_args()
    result = inspect(args.log.read_text(encoding="utf-8", errors="replace"), json.loads(RULES.read_bytes()))
    print(json.dumps(result, indent=2))
    raise SystemExit(0 if result["progression_gate"] else 1)


if __name__ == "__main__":
    main()
