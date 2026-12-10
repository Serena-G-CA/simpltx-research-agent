"""Bounded one-hop method graph retrieval; relations are authored guidance."""
import argparse
import json
from pathlib import Path
try:
    from .research_knowledge import load_cards, rank_cards, ROOT
except ImportError:
    from research_knowledge import load_cards, rank_cards, ROOT

RELATIONS = {"requires_check", "distinguish", "complements", "extends_under_conditions"}

def load_edges(root=ROOT):
    return validate_edges(root, {c["id"] for c in load_cards(root)})

def validate_edges(root, ids):
    edges = json.loads((root / "knowledge/relations.json").read_text(encoding="utf-8"))
    if not isinstance(edges,list):
        raise ValueError("relations must be a list")
    seen = set()
    for e in edges:
        s,t,r = e["source"],e["target"],e["relation"]
        key = (s,t,r)
        if s not in ids or t not in ids or s==t or r not in RELATIONS or key in seen:
            raise ValueError("invalid or duplicate relation: "+str(key))
        if not e["rationale"].strip() or not e["status"].strip():
            raise ValueError("missing rationale/status")
        seen.add(key)
    return edges

def investigate(query, limit=3, budget=10000, domain=None, root=ROOT):
    if type(budget) is not int or not 256<=budget<=30000:
        raise ValueError("budget 256..30000 required")
    rows = load_cards(root)
    direct = rank_cards(query, rows, limit, domain, budget)
    cards = {c["id"]:c for c in rows}
    edges = validate_edges(root, set(cards))
    packet = {"direct":direct["results"],"related":[],"relations":[],"omitted":direct["omitted"],
              "scope":"One-hop research guidance; relations are not proof or evidence. Domain filters apply to direct matches only."}
    def size():
        return len(json.dumps({k:packet[k] for k in ("direct","related","relations")},ensure_ascii=False,separators=(",",":")))
    # The packet budget includes all selected cards and edges, but excludes metadata.
    while size()>budget and packet["direct"]:
        packet["direct"].pop()
        packet["omitted"]+=1
    seeds = {c["id"] for c in packet["direct"]}
    included = set(seeds)
    priority = {"requires_check":0,"distinguish":1,"extends_under_conditions":2,"complements":3}
    for e in sorted(edges,key=lambda e:(priority[e["relation"]],e["source"],e["target"])):
        if e["source"] not in seeds:
            continue
        target=e["target"]
        added=target not in included
        if added:
            packet["related"].append(cards[target])
        packet["relations"].append(e)
        if size()>budget:
            packet["relations"].pop()
            if added:
                packet["related"].pop()
            packet["omitted"]+=1
        else:
            included.add(target)
    packet["payload_chars"]=size()
    return packet

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument("query",nargs="?")
    p.add_argument("--verify",action="store_true")
    p.add_argument("--limit",type=int,default=3)
    p.add_argument("--budget",type=int,default=10000)
    p.add_argument("--domain")
    a=p.parse_args()
    if a.verify:
        print(json.dumps({"cards":len(load_cards()),"relations":len(load_edges()),"scope":"structural validation only"}))
    elif a.query:
        print(json.dumps(investigate(a.query,a.limit,a.budget,a.domain),ensure_ascii=False,indent=2))
    else:
        p.error("query or --verify required")
if __name__=="__main__":
    main()
