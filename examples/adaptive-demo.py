"""Deterministic synthetic regression example; not a real model benchmark."""
import random
import tempfile
from pathlib import Path
import sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from scripts.experiments.adaptive_study import run

def evaluate(split,baseline,candidate):
    rng=random.Random(17 if split=="validation" else 31)
    rows=[]
    for i in range(20):
        y=2+rng.gauss(0,0.2)
        rows.append({"unit":f"{split}-{i}","baseline":(baseline-y)**2,"candidate":(candidate-y)**2})
    return rows
if __name__=="__main__":
    with tempfile.TemporaryDirectory() as d:
        state=run({"candidates":[0,1,2,3,4],"trials":5,"direction":"min"},Path(d)/"study",evaluate)
        assert state["selected"]==2 and state["status"]=="CONFIRMATION_OBSERVED"
        print(state["confirmation"]["analysis"])
