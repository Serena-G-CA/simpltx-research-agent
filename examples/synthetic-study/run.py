"""Actual public synthetic experiment, not an LLM benchmark or publication claim."""
import argparse
import json
import random
import sys
from pathlib import Path
from statistics import mean

def sample(seed,n):
    rng=random.Random(seed)
    return [(rng.uniform(-2,2),rng.gauss(0,0.35)) for _ in range(n)]

def evaluate(slope,rows):
    return mean((slope*x-(2*x+e))**2 for x,e in rows)

def main():
    p=argparse.ArgumentParser();p.add_argument("out",type=Path);a=p.parse_args()
    a.out.mkdir(parents=True,exist_ok=False)
    validation=sample(101,200);test=sample(202,200)
    slopes=[0.0,0.5,1.0,1.5,2.0,2.5,3.0]
    scores=[{"slope":b,"validation_mse":evaluate(b,validation)} for b in slopes]
    chosen=min(scores,key=lambda r:r["validation_mse"])["slope"]
    result={"selection":scores,"chosen_slope":chosen,"test_mse":evaluate(chosen,test),"baseline_test_mse":evaluate(0,test),"n_validation":200,"n_test":200,"scope":"actual synthetic numerical experiment; not a model-quality evaluation"}
    (a.out/"results.json").write_text(json.dumps(result,indent=2))
    sys.path.insert(0,str(Path(__file__).resolve().parents[2]))
    from scripts.publication.paper_build import report
    best=float("inf");trials=[]
    for i,row in enumerate(scores):
        value=row["validation_mse"];status="KEEP" if value<best else "DISCARD";best=min(best,value)
        trials.append({"trial":i,"value":value,"status":status})
    ledger={"metric":"Validation MSE","trials":trials}
    text=f"Independent synthetic validation and test sets (n=200 each). Validation selected slope {chosen}. Held-out MSE: {result['test_mse']:.8f}. Zero-slope baseline MSE: {result['baseline_test_mse']:.8f}. This is a synthetic pipeline demonstration, not scientific novelty or an LLM evaluation."
    report(text,ledger,a.out/"paper")
    print(json.dumps(result,indent=2))
if __name__=="__main__":main()
