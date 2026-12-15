"""Descriptive benchmark failure diagnostics and synthetic counterexamples."""
import json
import math
from itertools import combinations
from statistics import mean


def binary(values):
    values = tuple(values)
    if not values or any(type(v) is not int or v not in (0, 1) for v in values):
        raise ValueError("nonempty binary integer outcomes required")
    return values


def reliability(trials, k):
    """Task-macro average of empirical all-success k-subsets, not pass@k."""
    if type(k) is not int or k < 1 or not trials:
        raise ValueError("positive k and tasks required")
    rows = [binary(row) for row in trials]
    n = len(rows[0])
    if n < k or any(len(row) != n for row in rows):
        raise ValueError("matched trial count at least k required")
    return {"tasks": len(rows), "trials_per_task": n, "k": k,
            "mean_success": mean(mean(row) for row in rows),
            "pass_all_k": mean(math.comb(sum(row), k) / math.comb(n, k) for row in rows)}


def group_summary(groups):
    if not groups:
        raise ValueError("prespecified groups required")
    rows = {name: binary(values) for name, values in groups.items()}
    rates = {name: {"n": len(row), "rate": mean(row)} for name, row in rows.items()}
    return {"aggregate": sum(map(sum, rows.values())) / sum(map(len, rows.values())),
            "worst_group": min(v["rate"] for v in rates.values()), "groups": rates}


def invariance(original, perturbed):
    """Matched correctness changes on externally verified label-preserving cases."""
    a, b = binary(original), binary(perturbed)
    if len(a) != len(b):
        raise ValueError("matched cases required")
    return {"pairs": len(a), "changed": sum(x != y for x, y in zip(a, b)),
            "degraded": sum(x > y for x, y in zip(a, b)),
            "both_correct": sum(x == y == 1 for x, y in zip(a, b))}


def proxy_reversals(proxy, target):
    """Higher-is-better scores, ties counted separately; no inference."""
    if len(proxy) < 2 or proxy.keys() != target.keys():
        raise ValueError("matched model scores required")
    if any(type(v) not in (int, float) or not math.isfinite(v)
           for scores in (proxy, target) for v in scores.values()):
        raise ValueError("finite scores required")
    result = {"pairs": 0, "reversed": 0, "tied": 0}
    for a, b in combinations(proxy, 2):
        result["pairs"] += 1
        x, y = proxy[a] - proxy[b], target[a] - target[b]
        if x == 0 or y == 0:
            result["tied"] += 1
        elif (x > 0) != (y > 0):
            result["reversed"] += 1
    return result


def demo():
    return {"scope": "SYNTHETIC_DIAGNOSTIC_ONLY",
            "reliability": {"concentrated": reliability([[1,1,1,1],[0,0,0,0]], 2),
                            "mixed": reliability([[1,1,0,0],[1,1,0,0]], 2)},
            "group_masking": group_summary({"majority": [1]*90, "minority": [0]*10}),
            "invariance": invariance([1,1,1,1], [1,0,1,0]),
            "proxy": proxy_reversals({"lookup": 1, "solver": .8}, {"lookup": .2, "solver": .9})}


if __name__ == "__main__":
    print(json.dumps(demo(), indent=2))
