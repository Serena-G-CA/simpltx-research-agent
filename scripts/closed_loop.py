"""Run the existing research agent, bounded validation loop, review and paper build."""
import argparse
import json
from pathlib import Path
try:
    from .research_orchestrator import run as draft_run,command
    from .experiment_search import run as search
    from .paper_build import report
    from .review_loop import review_loop
except ImportError:
    from research_orchestrator import run as draft_run,command
    from experiment_search import run as search
    from paper_build import report
    from review_loop import review_loop

def run(config,inputs,out,allow=False,network=False,compile_pdf=False):
    if not allow:raise ValueError("explicit authorization for trusted commands and model transmission required")
    config=Path(config).resolve();c=json.loads(config.read_text());out=Path(out).resolve();inputs=Path(inputs).resolve()
    if out==inputs or out.is_relative_to(inputs) or inputs.is_relative_to(out):
        raise ValueError("disjoint directories required")
    out.mkdir(parents=True,exist_ok=False,mode=0o700)
    search_result=search(c["search"],inputs,out/"search")
    if search_result["status"]!="COMPLETE":
        return {"status":"SEARCH_BLOCKED","search":search_result["status"]}
    # Make actual validation ledger available to the paper agent via a new frozen package.
    import shutil
    package=out/"package";shutil.copytree(inputs,package)
    with (package/"simpltx-validation-ledger.json").open("x",encoding="utf-8") as f:
        json.dump(search_result,f,indent=2)
    draft_state=draft_run(config,package,out/"draft",True,True,network)
    if draft_state["status"]!="DRAFT_READY":
        return {"status":"DRAFT_BLOCKED","draft":draft_state["status"]}
    draft=(out/"draft"/draft_state["draft"]).read_text()
    evidence=json.dumps(search_result,ensure_ascii=False)
    models=c["review_models"]
    def call(label,system,user):
        spec=models[label]
        rc,stdout,_=command(spec,out,json.dumps({"system":system,"user":user}),c["timeout"])
        if rc or not stdout.strip():raise RuntimeError("review model failed")
        return stdout
    review,revised=review_loop(draft,evidence,c["model_id"],c["reviewers"],call,out/"review",c.get("review_rounds",3))
    built=report(revised,search_result,out/"paper",compile_pdf)
    result={"status":"REVIEWED_DRAFT","review":review["status"],"build":built["status"],"scope":"exploratory draft; no automatic submission or certification"}
    (out/"summary.json").write_text(json.dumps(result,indent=2))
    return result

if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("config");p.add_argument("inputs");p.add_argument("output")
    p.add_argument("--allow-execution",action="store_true");p.add_argument("--allow-network",action="store_true");p.add_argument("--compile-pdf",action="store_true")
    a=p.parse_args()
    print(json.dumps(run(a.config,a.inputs,a.output,a.allow_execution,a.allow_network,a.compile_pdf),indent=2))
