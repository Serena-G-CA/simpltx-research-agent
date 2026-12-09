"""Run public real-data benchmark with explicit provider authorization and matched conditions."""
import argparse
import hashlib
import json
import random
import time
from pathlib import Path
try:
    from .benchmark import prompts, ROOT, equal
    from .debate import command_adapter, ORDER
    from .knowledge import retrieve
except ImportError:
    from benchmark import prompts, ROOT, equal
    from debate import command_adapter, ORDER
    from knowledge import retrieve

BASE = "Answer the research task. Return only the requested JSON object."
SKILL = "Apply evidence-first statistical research: inspect the supplied data, define the estimand and denominator, check units, recompute independently if possible, and reconcile numerical results. Do not invent data or claim tools ran. Return only the requested JSON object."

def sha(s):
    return hashlib.sha256(s.encode("utf-8")).hexdigest()

def run(config, out, trials, seed=17, call_factory=None):
    if not isinstance(config, dict) or not config or type(trials) is not int or not 1 <= trials <= 10:
        raise ValueError("nonempty model config and trials 1..10 required")
    if len(config) > 5:
        raise ValueError("maximum five configured providers per run")
    for label,spec in config.items():
        if not isinstance(label,str) or not label.strip() or not isinstance(spec,dict):
            raise ValueError("invalid model config")
    factory = call_factory or (lambda spec: command_adapter(dict.fromkeys(ORDER,spec)))
    calls = {label:factory(spec) for label,spec in config.items()}
    task_prompts = prompts()
    expected = json.loads((ROOT/"certified.json").read_text(encoding="utf-8"))
    schedule = [(label, mode, tid, trial) for label in config for mode in ("base","skill")
                for tid in task_prompts for trial in range(1,trials+1)]
    random.Random(seed).shuffle(schedule)
    out.mkdir(parents=True,exist_ok=False)
    rows=[]
    def save(status):
        (out/"results.json").write_text(json.dumps({"status":status,"seed":seed,"trials":trials,
            "planned_calls":len(schedule),"calls":rows,"summary":summarize(rows),
            "scope":"public two-dataset development suite; one call per condition; provider token usage not measured"},indent=2),encoding="utf-8")
    save("RUNNING")
    for i,(label,mode,tid,trial) in enumerate(schedule):
        prompt=task_prompts[tid]
        system=BASE if mode=="base" else SKILL
        if mode=="skill":
            cards=retrieve(prompt.split("\n")[0],limit=1)
            if cards:
                system += "\nMethodological context (not an answer key):\n"+cards[0]["content"]
        row={"model":label,"mode":mode,"task":tid,"trial":trial,"input_sha256":sha(system+"\n"+prompt)}
        start=time.monotonic()
        try:
            raw=calls[label]("author",system,prompt)
            if not isinstance(raw,str) or not raw.strip() or len(raw)>100000:
                raise ValueError("invalid provider output")
            file=f"response-{i:04d}.txt"
            (out/file).write_text(raw,encoding="utf-8")
            row.update(response=file,output_sha256=sha(raw))
            ans=json.loads(raw)
            if not isinstance(ans,dict) or set(ans)!=set(expected[tid]):
                raise ValueError("wrong answer field set")
            fields={key:equal(ans[key],val) for key,val in expected[tid].items()}
            row.update(status="SCORED",fields=fields,passed=all(fields.values()))
        except Exception as exc:
            row.update(status="ERROR",passed=False,error_type=type(exc).__name__)
        row["seconds"]=time.monotonic()-start
        rows.append(row)
        save("RUNNING")
    save("COMPLETE")
    return summarize(rows)

def summarize(rows):
    out={}
    for row in rows:
        key=row["model"]
        mode=row["mode"]
        bucket=out.setdefault(key,{}).setdefault(mode,{"attempts":0,"passed":0,"errors":0})
        bucket["attempts"]+=1
        bucket["passed"]+=int(row["passed"])
        bucket["errors"]+=int(row["status"]=="ERROR")
    for model in out.values():
        for stats in model.values():
            stats["pass_rate"]=stats["passed"]/stats["attempts"]
        if all(k in model for k in ("base","skill")):
            model["delta_skill_minus_base"]=model["skill"]["pass_rate"]-model["base"]["pass_rate"]
    return out

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("config",type=Path)
    p.add_argument("output",type=Path)
    p.add_argument("--trials",type=int,default=1)
    p.add_argument("--seed",type=int,default=17)
    p.add_argument("--allow-provider-calls",action="store_true")
    a=p.parse_args()
    if not a.allow_provider_calls:
        p.error("explicit --allow-provider-calls required; review cost and privacy")
    try:
        config=json.loads(a.config.read_text(encoding="utf-8"))
        print(json.dumps(run(config,a.output,a.trials,a.seed),indent=2))
        return 0
    except (ValueError,OSError,TypeError,KeyError) as exc:
        print("FAIL:",exc)
        return 1
if __name__=="__main__":
    raise SystemExit(main())
