"""Public, real-data numerical research benchmark; deterministic reference and grader."""
import argparse
import csv
import json
import math
from pathlib import Path
from statistics import mean, stdev
ROOT = Path(__file__).resolve().parents[1] / "benchmark"

def reference(root=ROOT):
    with (root / "data/norris.csv").open(newline="", encoding="utf-8") as stream:
        pairs = [(float(r["x"]), float(r["y"])) for r in csv.DictReader(stream)]
    x, y = zip(*pairs)
    n = len(x)
    mx, my = mean(x), mean(y)
    xx = math.fsum((a-mx)**2 for a in x)
    slope = math.fsum((a-mx)*(b-my) for a,b in pairs)/xx
    intercept = my-slope*mx
    sse = math.fsum((b-intercept-slope*a)**2 for a,b in pairs)
    sd = math.sqrt(sse/(n-2))
    r2 = 1-sse/math.fsum((b-my)**2 for b in y)
    with (root / "data/michelso.csv").open(newline="", encoding="utf-8") as stream:
        v = [float(r["y"]) for r in csv.DictReader(stream)]
    m = mean(v)
    lag = math.fsum((a-m)*(b-m) for a,b in zip(v[1:],v[:-1]))/math.fsum((a-m)**2 for a in v)
    return {"N01":{"n":n,"intercept":intercept,"slope":slope,"r_squared":r2},
            "N02":{"sse":sse,"residual_sd":sd,"slope_se":sd/math.sqrt(xx)},
            "M01":{"n":len(v),"mean":m,"sample_sd":stdev(v)}, "M02":{"lag1":lag}}

def equal(value, expected):
    return type(value) in (int,float) and math.isfinite(value) and math.isclose(value, expected, rel_tol=1e-5, abs_tol=1e-8)

def grade(answers, expected):
    if not isinstance(answers, dict) or set(answers) != set(expected):
        raise ValueError("answer IDs must match full task set")
    results = {}
    for tid, fields in expected.items():
        submitted = answers[tid]
        if not isinstance(submitted, dict) or set(submitted) != set(fields):
            raise ValueError("answer fields mismatch: " + tid)
        checks = {key:equal(submitted[key], val) for key,val in fields.items()}
        results[tid] = {"fields":checks,"pass":all(checks.values())}
    return {"tasks":results,"passed":sum(x["pass"] for x in results.values()),"total":len(results)}

def prompts(root=ROOT):
    tasks = json.loads((root / "tasks.json").read_text(encoding="utf-8"))
    return {t["id"]: t["prompt"]+"\nUse the supplied CSV below. Return only the requested JSON object.\n"+
            (root / "data" / (t["dataset"]+".csv")).read_text(encoding="utf-8") for t in tasks}

def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("action", choices=["verify","prompts","grade"])
    p.add_argument("--answers", type=Path)
    a = p.parse_args()
    expected = json.loads((ROOT / "certified.json").read_text(encoding="utf-8"))
    if a.action == "verify":
        result = grade(reference(), expected)
    elif a.action == "prompts":
        print(json.dumps(prompts(), indent=2)); return 0
    else:
        if a.answers is None:
            p.error("grade needs --answers")
        result = grade(json.loads(a.answers.read_text(encoding="utf-8")), expected)
    print(json.dumps(result, indent=2))
    return 0 if result["passed"] == result["total"] else 1
if __name__ == "__main__":
    raise SystemExit(main())
