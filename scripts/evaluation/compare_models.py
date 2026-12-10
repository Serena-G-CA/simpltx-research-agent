"""Run public real-data benchmark with explicit provider authorization and matched conditions."""
import argparse
import hashlib
import json
import random
import time
from pathlib import Path
from scripts.evaluation.benchmark import prompts, ROOT, equal
from scripts.writing.debate import command_adapter, ORDER
from scripts.research.research_knowledge import retrieve_orientation as retrieve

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

def summarize_pairs(rows, families):
    pairs={}
    for row in rows:
        if row["task"] not in families or row["mode"] not in ("base","skill") or type(row["passed"]) is not bool:
            raise ValueError("invalid result row")
        key=(row["model"],row["task"],row["trial"])
        pair=pairs.setdefault(key,{})
        if row["mode"] in pair:
            raise ValueError("duplicate paired outcome")
        pair[row["mode"]]=row["passed"]
    results={}
    for (model,task,trial),pair in pairs.items():
        if set(pair)!={"base","skill"}:
            raise ValueError("incomplete pair")
        family=results.setdefault(model,{}).setdefault(families[task],{"win":0,"loss":0,"both_pass":0,"both_fail":0})
        family["both_pass" if all(pair.values()) else "both_fail" if not any(pair.values()) else "win" if pair["skill"] else "loss"]+=1
    for model,data in results.items():
        if set(data)!=set(families.values()):
            raise ValueError("missing family coverage")
        coverage={(t,k) for (m,t,k) in pairs if m==model}
        trials={k for t,k in coverage}
        if coverage!={(t,k) for t in families for k in trials}:
            raise ValueError("unbalanced task/trial coverage")
        for family,counts in data.items():
            counts["pairs"]=sum(counts.values())
            counts["delta"]=(counts["win"]-counts["loss"])/counts["pairs"]
    return {m:{"families":d,"family_macro_delta":sum(v["delta"] for v in d.values())/len(d),
               "n_families":len(d),"inference":"descriptive only; correlated tasks/trials are not independent families"} for m,d in results.items()}

def paired_report(path):
    doc=json.loads(Path(path).read_text(encoding="utf-8"))
    if doc["status"]!="COMPLETE" or len(doc["calls"])!=doc["planned_calls"]:
        raise ValueError("comparison incomplete")
    tasks=json.loads((ROOT/"tasks.json").read_text(encoding="utf-8"))
    return summarize_pairs(doc["calls"],{t["id"]:t["dataset"] for t in tasks})

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("config",type=Path,nargs="?")
    p.add_argument("output",type=Path,nargs="?")
    p.add_argument("--paired-report",type=Path,help="summarize completed comparison without provider calls")
    p.add_argument("--trials",type=int,default=1)
    p.add_argument("--seed",type=int,default=17)
    p.add_argument("--allow-provider-calls",action="store_true")
    a=p.parse_args()
    if a.paired_report:
        if a.config or a.output or a.allow_provider_calls:
            p.error("--paired-report is a local reporting mode")
        try:
            print(json.dumps(paired_report(a.paired_report),indent=2))
            return 0
        except (ValueError,OSError,TypeError,KeyError) as exc:
            print("FAIL:",exc)
            return 1
    if not a.config or not a.output or not a.allow_provider_calls:
        p.error("config, output and explicit --allow-provider-calls required; review cost and privacy")
    try:
        config=json.loads(a.config.read_text(encoding="utf-8"))
        print(json.dumps(run(config,a.output,a.trials,a.seed),indent=2))
        return 0
    except (ValueError,OSError,TypeError,KeyError) as exc:
        print("FAIL:",exc)
        return 1
if __name__=="__main__":
    raise SystemExit(main())
