"""Two-step idea reconstruction with a frozen prediction and separately revealed reference.

This is an audit trail, not a secure sandbox, proof of blindness, or scientific grader.
Use an isolated model process with access only to the problem input.
"""
import argparse
import hashlib
import json
from pathlib import Path

DIMENSIONS = ("problem_abstraction", "decisive_obstacle", "mechanism",
              "validity_conditions", "evaluation_design", "alternative_value")
SCOPE = "Retrospective reconstruction; publication does not certify superiority, author thought process, or model blindness."


def read(path):
    raw = Path(path).read_bytes()
    if len(raw)>2_000_000:
        raise ValueError("artifact exceeds size limit")
    return json.loads(raw), hashlib.sha256(raw).hexdigest()


def text(value, key):
    if not isinstance(value,str) or not value.strip() or len(value)>20000:
        raise ValueError("missing or invalid "+key)


def problem_check(problem):
    if set(problem)!={"case_id","problem","known_constraints","information_cutoff"}:
        raise ValueError("problem packet must exclude title, authors, venue and solution metadata")
    for key in problem:
        text(problem[key],key)


def prediction_check(prediction):
    if set(prediction)!={"case_id","obstacle","candidates","selected","selection_reason"}:
        raise ValueError("invalid prediction schema")
    for key in ("case_id","obstacle","selected","selection_reason"):
        text(prediction[key],key)
    rows=prediction["candidates"]
    if not isinstance(rows,list) or not 1<=len(rows)<=5:
        raise ValueError("1..5 candidate mechanisms required")
    ids=set()
    for row in rows:
        for key in ("id","mechanism","assumptions","falsifier","decisive_test","resources"):
            text(row[key],key)
        if row["id"] in ids:
            raise ValueError("duplicate candidate")
        ids.add(row["id"])
    if prediction["selected"] not in ids:
        raise ValueError("unknown selected candidate")


def dump(path,obj):
    with Path(path).open("x",encoding="utf-8") as f:
        json.dump(obj,f,ensure_ascii=False,indent=2)


def freeze(problem_path,prediction_path,receipt_path):
    problem,ph=read(problem_path)
    prediction,ih=read(prediction_path)
    problem_check(problem)
    prediction_check(prediction)
    if prediction["case_id"]!=problem["case_id"]:
        raise ValueError("case mismatch")
    result={"case_id":problem["case_id"],"problem_sha256":ph,"prediction_sha256":ih,
            "scope":SCOPE}
    dump(receipt_path,result)
    return result


def compare(problem_path,prediction_path,receipt_path,reference_path,review_path,out):
    problem,ph=read(problem_path)
    prediction,ih=read(prediction_path)
    receipt,rh=read(receipt_path)
    problem_check(problem)
    prediction_check(prediction)
    if receipt.get("problem_sha256")!=ph or receipt.get("prediction_sha256")!=ih:
        raise ValueError("frozen prediction or problem changed")
    reference,ah=read(reference_path)
    review,gh=read(review_path)
    if len({x["case_id"] for x in (problem,prediction,receipt,reference,review)})!=1:
        raise ValueError("case mismatch")
    for key in ("title","source_url","actual_contribution","evidence_locator","scope"):
        text(reference[key],key)
    if not reference["source_url"].startswith("https://"):
        raise ValueError("primary reference URL required")
    if set(review["dimensions"])!=set(DIMENSIONS):
        raise ValueError("review each comparison dimension")
    for name,row in review["dimensions"].items():
        if row["verdict"] not in ("matched","partial","missed","different_valid","not_assessed"):
            raise ValueError("invalid dimension verdict")
        text(row["reason"],name)
        text(row["evidence"],name+" evidence")
    for key in ("strongest_missed_insight","transferable_lesson","alternative_assessment",
                "policy_change","new_holdout_test","leakage_note"):
        text(review[key],key)
    result={"case_id":problem["case_id"],"scope":SCOPE,
            "hashes":{"problem":ph,"prediction":ih,"receipt":rh,"reference":ah,"review":gh},
            "prediction":prediction,"reference":reference,"review":review}
    dump(out,result)
    return result


def main():
    p=argparse.ArgumentParser(description=__doc__)
    sub=p.add_subparsers(dest="action",required=True)
    f=sub.add_parser("freeze")
    c=sub.add_parser("compare")
    for s in (f,c):
        s.add_argument("problem",type=Path)
        s.add_argument("prediction",type=Path)
        s.add_argument("receipt",type=Path)
    for name in ("reference","review","output"):
        c.add_argument(name,type=Path)
    a=p.parse_args()
    if a.action=="freeze":
        result=freeze(a.problem,a.prediction,a.receipt)
    else:
        result=compare(a.problem,a.prediction,a.receipt,a.reference,a.review,a.output)
    print(json.dumps(result,ensure_ascii=False,indent=2))


if __name__=="__main__":
    main()
