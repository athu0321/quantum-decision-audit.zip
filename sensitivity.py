"""Show which projects enter the solution as available budget changes."""
import argparse
import json
from pathlib import Path
from audit import solve


def budget_sweep(data, minimum, maximum):
    if not 0 <= minimum <= maximum or maximum - minimum > 100:
        raise ValueError("Expected a nonnegative budget range of at most 101 values")
    rows = []
    for budget in range(minimum, maximum + 1):
        outcome = solve({**data, "budget": budget})
        rows.append({"budget": budget, "selected": outcome["selected"],
                     "value": outcome["value"], "cost": outcome["cost"]})
    return rows


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("instance", nargs="?", default=str(Path(__file__).with_name("example.json")))
    p.add_argument("--min-budget", type=int, default=0)
    p.add_argument("--max-budget", type=int, default=15)
    args = p.parse_args()
    print(json.dumps(budget_sweep(json.loads(Path(args.instance).read_text()),
                                  args.min_budget, args.max_budget), indent=2))
