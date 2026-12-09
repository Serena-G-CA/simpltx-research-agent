"""Explicit citation graph from locally supplied OpenAlex work records."""
import argparse
import json
import re
def work_id(s):
    m=re.fullmatch(r"(?:https://openalex.org/)?(W[0-9]+)",s)
    if not m:raise ValueError("invalid OpenAlex work ID")
    return m.group(1)
def graph(records):
    nodes={};edges=set()
    for r in records:
        key=work_id(r["id"])
        if key in nodes:raise ValueError("duplicate work")
        nodes[key]={"id":key,"title":r.get("display_name"),"year":r.get("publication_year"),"status":"supplied metadata"}
        for target in r.get("referenced_works",[]):
            t=work_id(target)
            if t!=key:edges.add((key,t))
    for _,t in sorted(edges):
        nodes.setdefault(t,{"id":t,"title":None,"year":None,"status":"unresolved reference"})
    return {"nodes":list(nodes.values()),"edges":[{"source":a,"target":b,"relation":"cites"} for a,b in sorted(edges)],"scope":"supplied citation metadata; citations do not establish intellectual dependence or novelty"}
if __name__=="__main__":
    p=argparse.ArgumentParser(description=__doc__);p.add_argument("records");a=p.parse_args()
    with open(a.records,encoding="utf-8") as f:print(json.dumps(graph(json.load(f)),ensure_ascii=False,indent=2))
