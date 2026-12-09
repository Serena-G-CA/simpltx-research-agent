"""Execute frozen private paper tasks using operator-configured commands.

Each condition receives identical task files; the operator must configure comparable
models, tools and compute. Graders receive only the blind output directory.
"""
import argparse
import json
import subprocess
import time
from pathlib import Path
from .real_paper_eval import freeze, plan, CONDITIONS
from .project import write_state

def run(config, packages, out, allow=False, runner=subprocess.run):
    if not allow:
        raise ValueError("explicit private-data transmission authorization required")
    packages, out = Path(packages).resolve(), Path(out).resolve()
    if packages == out or packages.is_relative_to(out) or out.is_relative_to(packages):
        raise ValueError("disjoint package and output directories required")
    commands=config["conditions"]
    if set(commands)!=set(CONDITIONS):
        raise ValueError("exactly three conditions required")
    for spec in commands.values():
        if not isinstance(spec["model"],str) or not spec["model"].strip() or not isinstance(spec["argv"],list) or not spec["argv"] or any(not isinstance(v,str) or not v for v in spec["argv"]):
            raise ValueError("named model and trusted argv required")
    if commands["base"]["model"] != commands["skill"]["model"]:
        raise ValueError("base and skill must use the same model identifier")
    timeout=config["timeout"]
    if type(timeout) is not int or not 1<=timeout<=3600:
        raise ValueError("timeout must be 1..3600 seconds")
    papers=config["papers"]
    schedule=plan(papers,config.get("seed",17))
    if any(Path(p).name!=p or p in (".","..") for p in papers):
        raise ValueError("paper IDs must be directory names")
    frozen={p:freeze(packages/p) for p in papers}
    out.mkdir(parents=True,exist_ok=False,mode=0o700)
    private=out/"private"; private.mkdir(mode=0o700)
    blind=out/"blind"; blind.mkdir()
    write_state(private/"schedule.json",schedule)
    write_state(private/"config.json",config)
    write_state(private/"inputs.json",frozen)
    rows=[]
    for job in schedule:
        paper=job["paper"]; spec=commands[job["condition"]]
        if freeze(packages/paper)!=frozen[paper]:
            raise ValueError("frozen input changed")
        work=blind/job["blind_id"];work.mkdir()
        payload=json.dumps({"package":str(packages/paper),"manifest":frozen[paper],"task":config["task"]})
        start=time.monotonic()
        row={"blind_id":job["blind_id"],"status":"FAILED"}
        try:
            p=runner(spec["argv"],cwd=work,input=payload,text=True,capture_output=True,timeout=timeout,check=False)
            if p.returncode or not p.stdout.strip() or len(p.stdout)>2000000:
                raise ValueError("missing bounded successful output")
            (work/"response.md").write_text(p.stdout,encoding="utf-8")
            row["status"]="OBSERVED"
        except (OSError,ValueError,subprocess.SubprocessError) as e:
            row["error"]=type(e).__name__
        row["seconds"]=time.monotonic()-start
        if freeze(packages/paper)!=frozen[paper]:
            raise ValueError("frozen input changed")
        rows.append(row)
        write_state(private/"runs.json",rows)
    return {"attempts":len(rows),"observed":sum(r["status"]=="OBSERVED" for r in rows),"scope":"execution only; independent grading required"}

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("config",type=Path);p.add_argument("packages",type=Path);p.add_argument("output",type=Path)
    p.add_argument("--allow-provider-calls",action="store_true")
    a=p.parse_args()
    print(json.dumps(run(json.loads(a.config.read_text()),a.packages,a.output,a.allow_provider_calls),indent=2))
if __name__=="__main__":
    main()
