"""Execute preauthorized named supplementary experiments; never run reviewer-generated argv."""
import json
import subprocess
from pathlib import Path
def supplemental_requests(reviews,allowed,max_jobs=3):
    if type(max_jobs) is not int or not 0<=max_jobs<=10:
        raise ValueError("invalid supplement budget")
    requested=[]
    for row in reviews:
        for name in row.get("experiment_requests",[]):
            if not isinstance(name,str):
                raise ValueError("invalid request")
            if name in allowed and name not in requested:
                requested.append(name)
    return requested[:max_jobs]

def run(reviews,registry,out,max_jobs=3,allow=False,before_execute=None):
    if not allow:raise ValueError("explicit execution authorization required")
    names=supplemental_requests(reviews,registry,max_jobs)
    out=Path(out);out.mkdir(parents=True,exist_ok=False)
    rows=[]
    for i,name in enumerate(names):
        spec=registry[name];argv=spec["argv"];timeout=spec.get("timeout",60)
        if not isinstance(argv,list) or not argv or any(not isinstance(x,str) or not x for x in argv) or type(timeout) is not int or not 1<=timeout<=600:
            raise ValueError("trusted registry command and bounded timeout required")
        work=out/f"job-{i:02d}";work.mkdir()
        if before_execute is not None: before_execute()
        try:
            with (work/"stdout.log").open("wb") as stdout,(work/"stderr.log").open("wb") as stderr:
                p=subprocess.run(argv,cwd=work,stdout=stdout,stderr=stderr,timeout=timeout,check=False)
            result=work/"metrics.json"
            if p.returncode or not result.is_file() or result.is_symlink() or result.stat().st_size>1000000:
                raise ValueError("missing observed output")
            m=json.loads(result.read_text())
            if not isinstance(m,dict):raise ValueError("expected metrics object")
            rows.append({"name":name,"status":"OBSERVED","metrics":m})
        except (OSError,ValueError,subprocess.SubprocessError) as exc:
            rows.append({"name":name,"status":"FAILED","error":type(exc).__name__})
    (out/"supplements.json").write_text(json.dumps(rows,indent=2))
    return rows
