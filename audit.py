"""Trace a small procurement decision from business constraints to QUBO."""
import argparse
import itertools
import json
from pathlib import Path


def evaluate(data, bits):
    items = data["items"]
    budget = data["budget"]
    cost = sum(x["cost"] * b for x, b in zip(items, bits))
    value = sum(x["value"] * b for x, b in zip(items, bits))
    conflicts = sum(bits[a] * bits[b] for a, b in data["conflicts"])
    return {"cost": cost, "value": value,
            "violations": {"budget_excess": max(0, cost - budget), "conflicting_pairs": conflicts},
            "feasible": cost <= budget and conflicts == 0}


def solve(data):
    items = data["items"]
    n = len(items)
    if not 1 <= n <= 20 or any(x["cost"] < 0 or x["value"] < 0 for x in items):
        raise ValueError("Expect 1..20 items with nonnegative integer costs and values")
    if any(not 0 <= a < n or not 0 <= b < n or a == b for a, b in data["conflicts"]):
        raise ValueError("Invalid conflict pair")
    best = None
    for bits in itertools.product((0, 1), repeat=n):
        row = evaluate(data, bits)
        if row["feasible"] and (best is None or (row["value"], -row["cost"], bits) > best[0]):
            best = ((row["value"], -row["cost"], bits), row)
    bits = best[0][2]
    return {"selected": [x["id"] for x, b in zip(items, bits) if b],
            "bits": list(bits), **best[1]}


def qubo_score(data, bits, penalty):
    """QUBO energy with binary slack bits appended after item bits.

    The slack bits represent unused budget. Squaring the linear budget
    equality yields a quadratic polynomial in the binary variables.
    """
    n = len(data["items"])
    width = data["budget"].bit_length()
    if len(bits) != n + width:
        raise ValueError("Expected item bits followed by binary budget slack bits")
    item_bits = bits[:n]
    unused_budget = sum((1 << k) * b for k, b in enumerate(bits[n:]))
    cost = sum(x["cost"] * b for x, b in zip(data["items"], item_bits))
    return (-sum(x["value"] * b for x, b in zip(data["items"], item_bits))
            + penalty * (cost + unused_budget - data["budget"]) ** 2
            + penalty * sum(item_bits[a] * item_bits[b] for a, b in data["conflicts"]))


def solve_qubo(data):
    """Enumerate QUBO bits for tiny examples; not a quantum hardware run."""
    n = len(data["items"])
    width = data["budget"].bit_length()
    if n + width > 22 or data["budget"] < 0 or any(x["cost"] != int(x["cost"]) for x in data["items"]):
        raise ValueError("QUBO demo needs integer costs and at most 22 total bits")
    penalty = 1 + sum(x["value"] for x in data["items"])
    best = min(itertools.product((0, 1), repeat=n + width),
               key=lambda bits: (qubo_score(data, bits, penalty), bits))
    row = evaluate(data, best[:n])
    return {"bits": list(best[:n]), "slack_bits": list(best[n:]),
            "energy": qubo_score(data, best, penalty), "penalty": penalty, **row}


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("instance", nargs="?", default=str(Path(__file__).with_name("example.json")))
    args = p.parse_args()
    data = json.loads(Path(args.instance).read_text())
    print(json.dumps({"exact": solve(data), "qubo_enumeration": solve_qubo(data)}, indent=2))
